"""Small Azure Boards CLI with dry-run writes and revision checks."""

import argparse
import json
import logging
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import quote


API_VERSION = "7.1"
AZURE_DEVOPS_RESOURCE = "499b84ac-1321-427f-aa17-267ca6975798"
TEXT_FIELDS = {
    "System.Title",
    "System.Description",
    "System.AreaPath",
    "System.IterationPath",
    "System.Tags",
    "System.State",
    "Microsoft.VSTS.Common.AcceptanceCriteria",
    "Microsoft.VSTS.Common.ValueArea",
}
NUMBER_FIELDS = {
    "Microsoft.VSTS.Common.Priority",
    "Microsoft.VSTS.Common.BusinessValue",
    "Microsoft.VSTS.Scheduling.StoryPoints",
    "Microsoft.VSTS.Scheduling.Effort",
}
HTML_FIELDS = {"System.Description", "Microsoft.VSTS.Common.AcceptanceCriteria"}
ASSIGNEE_FIELD = "System.AssignedTo"
RELATIONS = {
    "parent": "System.LinkTypes.Hierarchy-Reverse",
    "related": "System.LinkTypes.Related",
    "predecessor": "System.LinkTypes.Dependency-Reverse",
}


class BoardsError(Exception):
    pass


def positive_integer(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Use a positive integer.") from None
    if number <= 0:
        raise argparse.ArgumentTypeError("Use a positive integer.")
    return number


def organization_url(value: str) -> str:
    match = re.fullmatch(r"https://dev\.azure\.com/([a-zA-Z0-9-]+)/?", value)
    if not match:
        match = re.fullmatch(r"https://([a-zA-Z0-9-]+)\.visualstudio\.com/?", value)
    if not match:
        raise BoardsError(
            "Use an HTTPS Azure DevOps organisation URL without credentials."
        )
    return "https://dev.azure.com/" + match.group(1)


def read_fields(path: Path) -> dict[str, object]:
    try:
        fields = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise BoardsError(
            "Cannot read the fields file as a UTF-8 JSON object."
        ) from None
    if not isinstance(fields, dict) or not fields:
        raise BoardsError("The fields file must contain a non-empty JSON object.")
    for name, value in fields.items():
        if name in TEXT_FIELDS:
            valid = isinstance(value, str)
        elif name == ASSIGNEE_FIELD:
            valid = isinstance(value, str) and bool(value.strip())
        elif name in NUMBER_FIELDS:
            valid = (isinstance(value, int) and not isinstance(value, bool)) or (
                isinstance(value, float) and math.isfinite(value)
            )
        else:
            raise BoardsError("The fields file contains an unsupported field.")
        if not valid:
            raise BoardsError("The fields file contains a value of the wrong type.")
        if name == "System.Title" and not value.strip():
            raise BoardsError("System.Title must not be blank.")
    return fields


def azure_cli_command() -> list[str]:
    launcher = shutil.which("az")
    if not launcher:
        raise BoardsError("Azure CLI is missing. Install it and run az login first.")
    path = Path(launcher)
    if os.name == "nt" and path.suffix.lower() in {".cmd", ".bat"}:
        python = path.parent.parent / "python.exe"
        if not python.is_file():
            raise BoardsError(
                "Cannot safely invoke this Azure CLI batch launcher. "
                "Use the Windows Azure CLI installer with bundled Python."
            )
        # Bypass cmd.exe so URLs and paths cannot become shell commands.
        return [str(python), "-IB", "-X", "utf8", "-m", "azure.cli"]
    return [launcher]


class AzureCli:
    def request(
        self, method: str, url: str, body: object, *, write: bool = False
    ) -> dict[str, object]:
        command = azure_cli_command()
        with tempfile.TemporaryDirectory(prefix="azure-boards-") as directory:
            payload = Path(directory) / "request.json"
            payload.write_text(
                json.dumps(body, ensure_ascii=True, allow_nan=False), encoding="utf-8"
            )
            command += [
                "rest",
                "--method",
                method,
                "--url",
                url,
                "--resource",
                AZURE_DEVOPS_RESOURCE,
                "--headers",
                "Content-Type="
                + ("application/json-patch+json" if write else "application/json"),
                "--body",
                f"@{payload}",
                "--output",
                "json",
                "--only-show-errors",
            ]
            try:
                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=120,
                    check=False,
                    env={
                        **os.environ,
                        "AZURE_CORE_COLLECT_TELEMETRY": "false",
                        "PYTHONIOENCODING": "utf-8",
                    },
                )
            except (OSError, subprocess.TimeoutExpired, UnicodeError):
                raise BoardsError(self.failure_message(write)) from None
        if result.returncode:
            raise BoardsError(self.failure_message(write))
        try:
            response = json.loads(result.stdout)
        except json.JSONDecodeError:
            raise BoardsError(self.failure_message(write)) from None
        if not isinstance(response, dict):
            raise BoardsError(self.failure_message(write))
        return response

    @staticmethod
    def failure_message(write: bool) -> str:
        message = (
            "Azure CLI request failed. Check authentication and permissions separately."
        )
        if write:
            message += " The write outcome may be unknown. Inspect Azure Boards before retrying."
        return message


class HtmlContent(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tokens: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.tokens.append(("start", tag))
        for name, value in attrs:
            if name in {"href", "src"}:
                self.tokens.append((name, value or ""))

    def handle_endtag(self, tag: str) -> None:
        self.tokens.append(("end", tag))

    def handle_data(self, data: str) -> None:
        text = " ".join(data.split())
        if text:
            self.tokens.append(("text", text))


def matching_field(name: str, expected: object, actual: object) -> bool:
    if name == ASSIGNEE_FIELD and isinstance(expected, str):
        if isinstance(actual, str):
            return expected.casefold() == actual.casefold()
        if isinstance(actual, dict):
            unique_name = actual.get("uniqueName")
            display_name = actual.get("displayName")
            expected_name = expected.strip().casefold()
            if isinstance(unique_name, str) and (
                expected_name == unique_name.strip().casefold()
                or expected_name + "@education.gov.uk" == unique_name.strip().casefold()
            ):
                return True
            return isinstance(display_name, str) and expected_name == display_name.strip().casefold()
    if name in HTML_FIELDS and isinstance(expected, str) and isinstance(actual, str):
        left, right = HtmlContent(), HtmlContent()
        left.feed(expected)
        right.feed(actual)
        left.close()
        right.close()
        return left.tokens == right.tokens
    if name == "System.Tags" and isinstance(expected, str) and isinstance(actual, str):
        return {tag.strip() for tag in expected.split(";") if tag.strip()} == {
            tag.strip() for tag in actual.split(";") if tag.strip()
        }
    return expected == actual


def field_values(item: dict[str, object]) -> dict[str, object]:
    fields = item.get("fields")
    if not isinstance(fields, dict):
        raise BoardsError("Azure Boards returned an invalid work item.")
    return fields


def work_item_relations(item: dict[str, object]) -> list[tuple[str, int]]:
    relations = item.get("relations", [])
    if not isinstance(relations, list):
        raise BoardsError("Azure Boards returned invalid work item relations.")
    result = []
    for relation in relations:
        if not isinstance(relation, dict):
            raise BoardsError("Azure Boards returned an invalid relation.")
        kind, url = relation.get("rel"), relation.get("url")
        if isinstance(kind, str) and kind.startswith("System.LinkTypes."):
            if not isinstance(url, str) or not url.rsplit("/", 1)[-1].isdigit():
                raise BoardsError("Azure Boards returned an invalid work item link.")
            result.append((kind, int(url.rsplit("/", 1)[-1])))
    return result


class Boards:
    def __init__(self, organization: str, project: str, cli: AzureCli) -> None:
        self.organization = organization_url(organization)
        if (
            not project.strip()
            or project in {".", ".."}
            or any(character in project for character in "/\\")
            or any(ord(character) < 32 for character in project)
        ):
            raise BoardsError("Use a non-empty Azure DevOps project name.")
        self.project = project
        self.api = f"{self.organization}/{quote(project, safe='')}/_apis/wit"
        self.cli = cli

    def url(self, path: str) -> str:
        return f"{self.api}/{path}?api-version={API_VERSION}"

    def get(self, ids: list[int]) -> list[dict[str, object]]:
        ids = list(dict.fromkeys(ids))
        if not 1 <= len(ids) <= 200 or any(
            type(value) is not int or value <= 0 for value in ids
        ):
            raise BoardsError("Read between 1 and 200 distinct positive work item IDs.")
        response = self.cli.request(
            "post", self.url("workitemsbatch"), {"ids": ids, "$expand": "Relations"}
        )
        values = response.get("value")
        if not isinstance(values, list):
            raise BoardsError("Azure Boards returned an invalid batch response.")
        items = {}
        for item in values:
            if not isinstance(item, dict) or type(item.get("id")) is not int:
                raise BoardsError("Azure Boards returned an invalid work item.")
            if field_values(item).get("System.TeamProject") != self.project:
                raise BoardsError("A work item is outside the selected project.")
            if type(item.get("rev")) is not int or item["rev"] <= 0:
                raise BoardsError("Azure Boards returned an invalid revision.")
            items[item["id"]] = item
        if set(items) != set(ids):
            raise BoardsError("Azure Boards did not return every requested work item.")
        return [items[item_id] for item_id in ids]

    def relation(self, kind: str, target: int) -> dict[str, object]:
        return {
            "op": "add",
            "path": "/relations/-",
            "value": {"rel": kind, "url": f"{self.api}/workitems/{target}"},
        }

    def change(
        self,
        command: str,
        *,
        fields: dict[str, object],
        item_type: str = "",
        item_id: int | None = None,
        revision: int | None = None,
        parent: int | None = None,
        relation: str | None = None,
        target: int | None = None,
        apply: bool = False,
    ) -> dict[str, object]:
        patch = []
        if revision is not None:
            patch.append({"op": "test", "path": "/rev", "value": revision})
        patch += [
            {"op": "add", "path": f"/fields/{name}", "value": value}
            for name, value in fields.items()
        ]
        expected_relation = None
        if command == "create":
            if "System.Title" not in fields or not item_type.strip():
                raise BoardsError(
                    "Creation requires System.Title and a work item type."
                )
            if parent is not None:
                expected_relation = (RELATIONS["parent"], parent)
        elif command == "link":
            if item_id == target:
                raise BoardsError("A work item cannot link to itself.")
            expected_relation = (RELATIONS[relation], target)
        if expected_relation:
            patch.append(self.relation(*expected_relation))
        preview = {
            "mode": "dry-run",
            "operation": command,
            "organization": self.organization,
            "project": self.project,
            "id": item_id,
            "revision": revision,
            "type": item_type or None,
            "field_names": sorted(fields),
            "relation": relation or ("parent" if parent is not None else None),
            "target": target if target is not None else parent,
        }
        if not apply:
            return preview
        ids = [value for value in (item_id, parent, target) if value is not None]
        existing = {item["id"]: item for item in self.get(ids)} if ids else {}
        if item_id is not None and existing[item_id]["rev"] != revision:
            raise BoardsError(
                "Revision changed. Read the work item again before updating."
            )
        if command == "link":
            current = work_item_relations(existing[item_id])
            if expected_relation in current:
                return {
                    "id": item_id,
                    "revision": revision,
                    "verified": True,
                    "changed": False,
                }
            if relation == "parent" and any(
                kind == RELATIONS["parent"] for kind, _ in current
            ):
                raise BoardsError(
                    "A parent already exists. This tool does not reparent items."
                )
        path = (
            f"workitems/${quote(item_type, safe='')}"
            if command == "create"
            else f"workitems/{item_id}"
        )
        response = self.cli.request(
            "post" if command == "create" else "patch",
            self.url(path),
            patch,
            write=True,
        )
        saved_id = response.get("id")
        if (
            type(saved_id) is not int
            or saved_id <= 0
            or (item_id is not None and saved_id != item_id)
        ):
            raise BoardsError(
                "Write response has no valid ID. Inspect Azure Boards before retrying."
            )
        try:
            saved = self.get([saved_id])[0]
            actual = field_values(saved)
            if any(
                not matching_field(name, value, actual.get(name))
                for name, value in fields.items()
            ):
                raise BoardsError("Saved fields do not match the request.")
            if command == "create" and actual.get("System.WorkItemType") != item_type:
                raise BoardsError("Saved work item type does not match the request.")
            if expected_relation and expected_relation not in work_item_relations(
                saved
            ):
                raise BoardsError("The requested work item relation was not saved.")
        except BoardsError:
            raise BoardsError(
                f"Write returned work item {saved_id}, but verification failed. "
                "Read that item before retrying; do not repeat the write automatically."
            ) from None
        return {
            "id": saved_id,
            "revision": saved["rev"],
            "verified": True,
            "changed": True,
            "url": f"{self.organization}/{quote(self.project, safe='')}/_workitems/edit/{saved_id}",
        }


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument(
        "--organization", required=True, help="HTTPS Azure DevOps organisation URL."
    )
    result.add_argument(
        "--project", required=True, help="Exact project name, not its GUID."
    )
    commands = result.add_subparsers(dest="command", required=True)
    get = commands.add_parser("get", help="Read up to 200 work items.")
    get.add_argument("--ids", nargs="+", required=True, type=positive_integer)
    get.add_argument(
        "--details",
        action="store_true",
        help="Include supported field values and work item relations.",
    )
    for name in ("create", "update", "link"):
        command = commands.add_parser(
            name, help=f"{name.capitalize()} only when --apply is supplied."
        )
        command.add_argument(
            "--apply", action="store_true", help="Perform the write and verify it."
        )
        if name in {"create", "update"}:
            command.add_argument(
                "--fields", required=True, type=Path, help="UTF-8 JSON field object."
            )
        if name == "create":
            command.add_argument("--type", required=True, dest="item_type")
            command.add_argument("--parent", type=positive_integer)
            command.add_argument(
                "--assigned-to",
                help="Azure Boards assignee by display name or unique name.",
            )
            command.add_argument(
                "--sprint",
                help="Sprint name, such as 'Sprint 80', or a full iteration path.",
            )
        else:
            command.add_argument(
                "--id", required=True, type=positive_integer, dest="item_id"
            )
            command.add_argument("--revision", required=True, type=positive_integer)
            command.add_argument(
                "--assigned-to",
                help="Azure Boards assignee by display name or unique name.",
            )
            command.add_argument(
                "--iteration",
                help="Full iteration path, or a sprint name such as 'Sprint 80'.",
            )
        if name == "link":
            command.add_argument("--relation", required=True, choices=RELATIONS)
            command.add_argument("--target", required=True, type=positive_integer)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        boards = Boards(args.organization, args.project, AzureCli())
        if args.command == "get":
            output = []
            for item in boards.get(args.ids):
                fields = field_values(item)
                summary = {
                    "id": item["id"],
                    "revision": item["rev"],
                    "title": fields.get("System.Title"),
                    "type": fields.get("System.WorkItemType"),
                    "state": fields.get("System.State"),
                }
                if args.details:
                    summary["fields"] = {
                        name: value
                        for name, value in fields.items()
                        if name in TEXT_FIELDS | NUMBER_FIELDS
                    }
                    summary["relations"] = [
                        {"type": kind, "target": target}
                        for kind, target in work_item_relations(item)
                    ]
                output.append(summary)
        else:
            options = vars(args).copy()
            for name in ("organization", "project", "command"):
                del options[name]
            options["fields"] = (
                read_fields(args.fields) if hasattr(args, "fields") else {}
            )
            assigned_to = options.pop("assigned_to", None)
            if assigned_to:
                options["fields"][ASSIGNEE_FIELD] = assigned_to
            sprint = options.pop("sprint", None)
            iteration = options.pop("iteration", None)
            if sprint:
                options["fields"]["System.IterationPath"] = (
                    sprint
                    if "\\" in sprint
                    else f"{boards.project}\\{sprint}"
                )
            if iteration:
                options["fields"]["System.IterationPath"] = (
                    iteration
                    if "\\" in iteration
                    else f"{boards.project}\\{iteration}"
                )
            output = boards.change(args.command, **options)
        print(json.dumps(output, ensure_ascii=True, allow_nan=False, indent=2))
        return 0
    except BoardsError as error:
        logging.error("%s", error)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
