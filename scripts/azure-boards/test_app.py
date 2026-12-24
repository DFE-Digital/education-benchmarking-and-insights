import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import app


ORGANIZATION = "https://dev.azure.com/example-org"
PROJECT = "example-project"


def work_item(
    item_id: int,
    revision: int = 1,
    *,
    fields: dict[str, object] | None = None,
    relations: list[dict[str, object]] | None = None,
) -> dict[str, object]:
    return {
        "id": item_id,
        "rev": revision,
        "fields": {
            "System.TeamProject": PROJECT,
            "System.Title": "Example item",
            "System.WorkItemType": "User Story",
            **(fields or {}),
        },
        "relations": relations or [],
    }


def batch(*items: dict[str, object]) -> dict[str, object]:
    return {"value": list(items), "count": len(items)}


class BoardsCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.fields_path = Path(self.directory.name) / "fields.json"

    def fields(self, values: dict[str, object]) -> str:
        self.fields_path.write_text(json.dumps(values), encoding="utf-8")
        return str(self.fields_path)

    def invoke(
        self, *arguments: str, project: str = PROJECT
    ) -> tuple[int, str]:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = app.main(
                ["--organization", ORGANIZATION, "--project", project, *arguments]
            )
        return status, output.getvalue()

    @patch.object(app.AzureCli, "request")
    def test_create_dry_run_does_not_contact_azure_or_print_field_values(self, request):
        status, output = self.invoke(
            "create",
            "--type",
            "User Story",
            "--parent",
            "100",
            "--fields",
            self.fields({"System.Title": "Private draft content"}),
        )

        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output)["mode"], "dry-run")
        self.assertNotIn("Private draft content", output)
        request.assert_not_called()

    @patch.object(app.AzureCli, "request")
    def test_create_accepts_assignee_and_sprint_options(self, request):
        status, output = self.invoke(
            "create",
            "--type",
            "User Story",
            "--parent",
            "100",
            "--assigned-to",
            "murdo.moyse",
            "--sprint",
            "Sprint 80",
            "--fields",
            self.fields({"System.Title": "Add agent tooling"}),
        )

        self.assertEqual(status, 0)
        preview = json.loads(output)
        request.assert_not_called()
        self.assertEqual(preview["relation"], "parent")
        self.assertEqual(preview["target"], 100)
        self.assertIn("System.AssignedTo", preview["field_names"])
        self.assertIn("System.IterationPath", preview["field_names"])

    @patch.object(app.AzureCli, "request")
    def test_update_accepts_assignee_and_iteration_options(self, request):
        request.side_effect = [
            batch(
                work_item(
                    101,
                    revision=3,
                    fields={"System.TeamProject": "s198-DfE-Benchmarking-service"},
                )
            ),
            {"id": 101},
            batch(
                work_item(
                    101,
                    revision=4,
                    fields={
                        "System.TeamProject": "s198-DfE-Benchmarking-service",
                        "System.Title": "Updated story",
                        "System.AssignedTo": {
                            "uniqueName": "murdo.moyse@education.gov.uk"
                        },
                        "System.IterationPath":
                            "s198-DfE-Benchmarking-service\\Sprint 80",
                    },
                )
            ),
        ]

        status, output = self.invoke(
            "update",
            "--id",
            "101",
            "--revision",
            "3",
            "--assigned-to",
            "murdo.moyse",
            "--iteration",
            "Sprint 80",
            "--fields",
            self.fields({"System.Title": "Updated story"}),
            "--apply",
            project="s198-DfE-Benchmarking-service",
        )

        self.assertEqual(status, 0)
        self.assertTrue(json.loads(output)["verified"])
        patch_body = request.call_args_list[1].args[2]
        assigned_field = next(
            operation
            for operation in patch_body
            if operation["path"].endswith("/System.AssignedTo")
        )
        iteration_field = next(
            operation
            for operation in patch_body
            if operation["path"].endswith("/System.IterationPath")
        )
        self.assertEqual(assigned_field["value"], "murdo.moyse")
        self.assertEqual(
            iteration_field["value"], "s198-DfE-Benchmarking-service\\Sprint 80"
        )

    @patch.object(app.AzureCli, "request")
    def test_create_adds_parent_atomically_and_reads_saved_item_back(self, request):
        request.side_effect = [
            batch(work_item(100, fields={"System.WorkItemType": "Feature"})),
            {"id": 101},
            batch(
                work_item(
                    101,
                    fields={"System.Title": "New story"},
                    relations=[
                        {
                            "rel": "System.LinkTypes.Hierarchy-Reverse",
                            "url": ORGANIZATION + "/_apis/wit/workItems/100",
                        }
                    ],
                )
            ),
        ]

        status, output = self.invoke(
            "create",
            "--type",
            "User Story",
            "--parent",
            "100",
            "--fields",
            self.fields({"System.Title": "New story"}),
            "--apply",
        )

        self.assertEqual(status, 0)
        self.assertTrue(json.loads(output)["verified"])
        create = request.call_args_list[1]
        self.assertEqual(create.args[0], "post")
        self.assertIn("$User%20Story", create.args[1])
        self.assertEqual(create.args[2][-1]["path"], "/relations/-")
        self.assertEqual(request.call_count, 3)

    @patch.object(app.AzureCli, "request")
    def test_update_checks_revision_and_only_patches_requested_fields(self, request):
        request.side_effect = [
            batch(work_item(101, revision=3)),
            {"id": 101},
            batch(
                work_item(
                    101,
                    revision=4,
                    fields={"System.Description": "<p>Updated copy </p>"},
                )
            ),
        ]

        status, output = self.invoke(
            "update",
            "--id",
            "101",
            "--revision",
            "3",
            "--fields",
            self.fields({"System.Description": "<p>Updated copy</p>"}),
            "--apply",
        )

        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output)["revision"], 4)
        self.assertEqual(
            request.call_args_list[1].args[2],
            [
                {"op": "test", "path": "/rev", "value": 3},
                {
                    "op": "add",
                    "path": "/fields/System.Description",
                    "value": "<p>Updated copy</p>",
                },
            ],
        )

    @patch.object(app.AzureCli, "request")
    def test_stale_revision_stops_before_a_write(self, request):
        request.return_value = batch(work_item(101, revision=4))

        with self.assertLogs(level="ERROR") as messages:
            status, _ = self.invoke(
                "update",
                "--id",
                "101",
                "--revision",
                "3",
                "--fields",
                self.fields({"System.Title": "Updated"}),
                "--apply",
            )

        self.assertEqual(status, 1)
        self.assertIn("Revision changed", messages.output[0])
        self.assertEqual(request.call_count, 1)

    @patch.object(app.AzureCli, "request")
    def test_predecessor_link_is_revision_guarded_and_verified(self, request):
        relation = {
            "rel": "System.LinkTypes.Dependency-Reverse",
            "url": ORGANIZATION + "/_apis/wit/workItems/100",
        }
        request.side_effect = [
            batch(work_item(101, revision=3), work_item(100)),
            {"id": 101},
            batch(work_item(101, revision=4, relations=[relation])),
        ]

        status, output = self.invoke(
            "link",
            "--id",
            "101",
            "--revision",
            "3",
            "--relation",
            "predecessor",
            "--target",
            "100",
            "--apply",
        )

        self.assertEqual(status, 0)
        self.assertTrue(json.loads(output)["verified"])
        patch_body = request.call_args_list[1].args[2]
        self.assertEqual(patch_body[0], {"op": "test", "path": "/rev", "value": 3})
        self.assertEqual(
            patch_body[1]["value"]["rel"], "System.LinkTypes.Dependency-Reverse"
        )

    @patch.object(app.AzureCli, "request")
    def test_existing_link_is_a_verified_no_op(self, request):
        request.return_value = batch(
            work_item(
                101,
                revision=3,
                relations=[
                    {
                        "rel": "System.LinkTypes.Related",
                        "url": ORGANIZATION + "/_apis/wit/workItems/100",
                    }
                ],
            ),
            work_item(100),
        )

        status, output = self.invoke(
            "link",
            "--id",
            "101",
            "--revision",
            "3",
            "--relation",
            "related",
            "--target",
            "100",
            "--apply",
        )

        self.assertEqual(status, 0)
        self.assertFalse(json.loads(output)["changed"])
        self.assertEqual(request.call_count, 1)

    @patch.object(app.AzureCli, "request")
    def test_parent_link_does_not_replace_an_existing_parent(self, request):
        request.return_value = batch(
            work_item(
                101,
                revision=3,
                relations=[
                    {
                        "rel": "System.LinkTypes.Hierarchy-Reverse",
                        "url": ORGANIZATION + "/_apis/wit/workItems/99",
                    }
                ],
            ),
            work_item(100),
        )

        with self.assertLogs(level="ERROR") as messages:
            status, _ = self.invoke(
                "link",
                "--id",
                "101",
                "--revision",
                "3",
                "--relation",
                "parent",
                "--target",
                "100",
                "--apply",
            )

        self.assertEqual(status, 1)
        self.assertIn("does not reparent", messages.output[0])
        self.assertEqual(request.call_count, 1)

    @patch.object(app.AzureCli, "request")
    def test_reads_keep_requested_order_and_do_not_expose_identity_fields(
        self, request
    ):
        request.return_value = batch(
            work_item(
                102,
                fields={"System.AssignedTo": {"uniqueName": "identity@example.test"}},
            ),
            work_item(101),
        )

        status, output = self.invoke("get", "--ids", "101", "102", "101", "--details")

        self.assertEqual(status, 0)
        self.assertEqual([item["id"] for item in json.loads(output)], [101, 102])
        self.assertNotIn("identity@example.test", output)
        self.assertEqual(request.call_args.args[2]["ids"], [101, 102])

    @patch.object(app.AzureCli, "request")
    def test_cross_project_target_stops_before_linking(self, request):
        request.return_value = batch(
            work_item(101, revision=3),
            work_item(100, fields={"System.TeamProject": "another-project"}),
        )

        with self.assertLogs(level="ERROR"):
            status, _ = self.invoke(
                "link",
                "--id",
                "101",
                "--revision",
                "3",
                "--relation",
                "related",
                "--target",
                "100",
                "--apply",
            )

        self.assertEqual(status, 1)
        self.assertEqual(request.call_count, 1)

    @patch.object(app.AzureCli, "request")
    def test_invalid_fields_are_rejected_without_contacting_azure(self, request):
        cases = [
            {"System.Id": 101},
            {"System.Title": ""},
            {"System.Title": 123},
            {"Microsoft.VSTS.Scheduling.StoryPoints": float("nan")},
            {"Microsoft.VSTS.Scheduling.StoryPoints": True},
            {},
        ]
        for values in cases:
            with self.subTest(values=values), self.assertLogs(level="ERROR"):
                status, _ = self.invoke(
                    "create",
                    "--type",
                    "User Story",
                    "--fields",
                    self.fields(values),
                )
                self.assertEqual(status, 1)
        request.assert_not_called()

    @patch.object(app.AzureCli, "request")
    def test_failed_read_back_reports_created_id_without_repeating_creation(
        self, request
    ):
        request.side_effect = [{"id": 101}, app.BoardsError("Read failed")]

        with self.assertLogs(level="ERROR") as messages:
            status, _ = self.invoke(
                "create",
                "--type",
                "User Story",
                "--fields",
                self.fields({"System.Title": "Private draft content"}),
                "--apply",
            )

        self.assertEqual(status, 1)
        self.assertIn("work item 101", messages.output[0])
        self.assertNotIn("Private draft content", messages.output[0])
        self.assertEqual(request.call_count, 2)

    @patch.object(app.AzureCli, "request")
    def test_verification_rejects_a_changed_link_destination_in_html(self, request):
        request.side_effect = [
            {"id": 101},
            batch(
                work_item(
                    101,
                    fields={
                        "System.Title": "Example item",
                        "System.Description": '<p><a href="https://example.test/other">Read</a></p>',
                    },
                )
            ),
        ]
        with self.assertLogs(level="ERROR"):
            status, _ = self.invoke(
                "create",
                "--type",
                "User Story",
                "--fields",
                self.fields(
                    {
                        "System.Title": "Example item",
                        "System.Description": '<p><a href="https://example.test/expected">Read</a></p>',
                    }
                ),
                "--apply",
            )
        self.assertEqual(status, 1)

    @patch.object(app.AzureCli, "request")
    def test_batch_accepts_exactly_200_items(self, request):
        request.return_value = batch(*(work_item(value) for value in range(1, 201)))

        status, output = self.invoke("get", "--ids", *map(str, range(1, 201)))

        self.assertEqual(status, 0)
        self.assertEqual(len(json.loads(output)), 200)
        self.assertEqual(request.call_count, 1)

    @patch.object(app.AzureCli, "request")
    def test_batch_limit_is_enforced_before_contacting_azure(self, request):
        with self.assertLogs(level="ERROR"):
            status, _ = self.invoke("get", "--ids", *map(str, range(1, 202)))
        self.assertEqual(status, 1)
        request.assert_not_called()

    @patch("app.azure_cli_command", return_value=["azure-cli"])
    @patch("app.subprocess.run")
    def test_transport_uses_json_file_and_argument_list_then_removes_payload(
        self, run, command
    ):
        body = {"System.Description": "Unicode \u00a3 and shell characters & % !"}
        observed = {}

        def capture(arguments, **kwargs):
            payload = Path(arguments[arguments.index("--body") + 1][1:])
            observed["payload"] = payload
            observed["body"] = json.loads(payload.read_text(encoding="utf-8"))
            observed["arguments"] = arguments
            return subprocess.CompletedProcess(arguments, 0, '{"id": 101}', "")

        run.side_effect = capture
        response = app.AzureCli().request(
            "post",
            ORGANIZATION
            + "/Example%20Project/_apis/wit/workitems/$User%20Story?api-version=7.1",
            body,
            write=True,
        )

        self.assertEqual(response["id"], 101)
        self.assertEqual(observed["body"], body)
        self.assertNotIn(body["System.Description"], observed["arguments"])
        self.assertFalse(observed["payload"].exists())
        self.assertFalse(run.call_args.kwargs.get("shell", False))

    @patch("app.azure_cli_command", return_value=["azure-cli"])
    @patch(
        "app.subprocess.run", side_effect=subprocess.TimeoutExpired("azure-cli", 120)
    )
    def test_write_timeout_is_not_retried_and_has_an_explicit_unknown_outcome(
        self, run, command
    ):
        with self.assertRaisesRegex(app.BoardsError, "outcome may be unknown"):
            app.AzureCli().request("post", ORGANIZATION, [], write=True)
        self.assertEqual(run.call_count, 1)


if __name__ == "__main__":
    unittest.main()
