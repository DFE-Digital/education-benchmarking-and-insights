# Azure Boards CLI reference

This draft wraps authenticated Azure CLI requests with batch reads, dry-run writes,
revision checks and read-back verification. It requires Python 3.10 or later and
Azure CLI. It has no third-party Python dependencies and does not require the
Azure DevOps CLI extension.

## Authentication

The wrapper uses the current Azure CLI login. Complete `az login` separately,
using the organisation's approved tenant and MFA process. The wrapper does not
accept, retrieve or store credentials.

The user must complete `az login` separately as setup, before agent use.
Agents must not start `az login`, open a browser sign-in flow or request credentials.
Before an Azure Boards operation, agents must run `az account show --only-show-errors --output none`.
Authentication and permission failures must stop the operation for human review.

On Windows, a batch-file Azure CLI launcher must have the bundled `python.exe`
provided by the Azure CLI installer. The wrapper invokes that interpreter directly
to avoid `cmd.exe` interpreting URLs or paths as shell commands.

## Commands

Global options must precede the command.

| Option | Meaning |
| :--- | :--- |
| `--organization` | Required HTTPS URL: `https://dev.azure.com/<organisation>` or `https://<organisation>.visualstudio.com`. Credentials, extra paths and query strings are rejected. |
| `--project` | Required exact project name, not a project GUID. All referenced items must belong to this project. |

| Command | Required options | Optional options | Behaviour |
| :--- | :--- | :--- | :--- |
| `get` | `--ids ID [ID ...]` | `--details` | Reads up to 200 distinct IDs in one batch, preserving requested order and removing duplicate IDs. |
| `create` | `--type TYPE --fields PATH` | `--parent ID --assigned-to USER --sprint SPRINT --apply` | Creates one item. The fields must include `System.Title`. A supplied parent is linked in the same request. |
| `update` | `--id ID --revision REV --fields PATH` | `--assigned-to USER --iteration SPRINT --apply` | Patches only the supplied fields, guarded by the supplied revision. |
| `link` | `--id ID --revision REV --relation TYPE --target ID` | `--apply` | Adds a `parent`, `related` or `predecessor` link. Existing identical links are a no-op; reparenting is refused. |

Reads return JSON summaries with ID, revision, title, type and state. `--details`
adds supported field values and work item relations, but does not print identity
objects or complete raw API responses.

Write commands are dry-runs unless `--apply` is present. A dry-run makes no Azure
requests and returns the destination, field names and relationship metadata,
not the field contents. It does not check remote permissions, revisions or rules.

An applied write returns its ID, current revision, URL and verification result.
Errors return exit code `1`; invalid command syntax returns `2`. No error path
prints raw Azure CLI responses, which can contain sensitive data.

## Fields file

The file is a UTF-8 JSON object using Azure DevOps field reference names.
Descriptions and acceptance criteria use HTML, not Markdown.

```json
{
  "System.Title": "Example technical improvement",
  "System.Description": "<h2>Context</h2><p>Describe the approved work.</p>",
  "Microsoft.VSTS.Common.AcceptanceCriteria": "<ol><li>Given the input, when the action runs, then the expected result occurs.</li></ol>",
  "System.Tags": "agent-draft"
}
```

Supported string fields are `System.Title`, `System.Description`,
`System.AreaPath`, `System.IterationPath`, `System.Tags`, `System.State`,
`Microsoft.VSTS.Common.AcceptanceCriteria` and `Microsoft.VSTS.Common.ValueArea`.
Titles must not be blank.

Supported numeric fields are `Microsoft.VSTS.Common.Priority`,
`Microsoft.VSTS.Common.BusinessValue`, `Microsoft.VSTS.Scheduling.StoryPoints`
and `Microsoft.VSTS.Scheduling.Effort`. Boolean and non-finite numeric values are
rejected. Other fields, including identity and read-only fields, are rejected.
Field deletion, custom fields and item deletion are outside this draft's scope.

## How to read and update an item

From the repository root in PowerShell, set the organisation and project:

```powershell
$boards = @(
    'scripts\azure-boards\app.py',
    '--organization', 'https://dev.azure.com/example-org',
    '--project', 'example-project'
)
python @boards get --ids 12345 --details
```

Put the proposed field values in a JSON file outside the repository, such as
`$env:TEMP\azure-boards-fields.json`. Preview the update using the revision
returned by `get`:

```powershell
python @boards update --id 12345 --revision 3 --fields "$env:TEMP\azure-boards-fields.json"
```

After review, repeat the command with `--apply`:

```powershell
python @boards update --id 12345 --revision 3 --fields "$env:TEMP\azure-boards-fields.json" --apply
```

The wrapper checks the current revision, includes a server-side revision test,
then reads the saved item back. Unspecified fields and existing relationships
are not included in the patch.

## How to create or link an item

Use the fields file with a title and any required area, iteration or content.
Omitted fields use Azure DevOps defaults; the wrapper does not inherit a parent's
area or assign a sprint.

```powershell
python @boards create --type 'User Story' --parent 12345 --fields "$env:TEMP\azure-boards-fields.json"
python @boards link --id 12346 --revision 1 --relation predecessor --target 12347
```

The convenience options simplify the most frequent workflow:

```powershell
python @boards create --type 'User Story' --parent 12345 --assigned-to murdo.moyse --sprint 'Sprint 80' --fields "$env:TEMP\azure-boards-fields.json"
python @boards update --id 12346 --revision 1 --assigned-to murdo.moyse --iteration 'Sprint 80' --fields "$env:TEMP\azure-boards-fields.json"
```

`--assigned-to` accepts a display name or Azure Boards unique name. `murdo.moyse`
is accepted as the shorthand for `murdo.moyse@education.gov.uk`. `--sprint` and
`--iteration` accept a full iteration path or a sprint name. A sprint name is
prefixed with the selected project name.

These are previews. Add `--apply` only after approval. For a predecessor link,
the target is the item that must precede the source item.

## Verification and failure handling

Every applied change is read back. Requested fields, item type on creation and
requested links are checked. HTML verification ignores whitespace differences
and presentation attributes added by Azure DevOps, but checks element structure,
text and link/image destinations. Tags are compared without ordering.

The wrapper never retries requests. A timeout or CLI failure during a write can
have an unknown outcome. Inspect Azure Boards before retrying; a failed command
does not prove that no item was created. If creation returned an ID but read-back
failed, the error includes that ID. A successful write is not rolled back when
verification fails.

Keep payloads, response exports and logs outside Git. Titles and descriptions
can contain sensitive information even though identity objects are omitted.
Dry-run approval applies to the actual fields file, not just its metadata preview.
The wrapper uses temporary request files and removes them after each CLI call.
It does not create an audit journal; record returned IDs in the agent's approved
session storage. Stop an agent on errors rather than blindly repeating writes.

## Tests

Run the standard-library tests from the repository root:

```powershell
python -m unittest discover -s scripts\azure-boards -p 'test_*.py' -v
```

Tests replace Azure CLI I/O and do not contact Azure DevOps or create work items.
