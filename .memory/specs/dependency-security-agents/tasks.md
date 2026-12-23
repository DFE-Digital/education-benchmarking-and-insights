---
title: "Tasks: Dependency and security agents"
---

## 1. Approval

- [x] 1.1 Approve this proposal and confirm fix preparation with human review, no automatic merge or alert dismissal.

## 2. PR 1: Consolidated Agent and Guides

- [x] 2.1 Read module guidance and documented test commands; map affected ecosystems and cross-module consumers.
- [x] 2.2 Replace the original three profiles with the single exception-handling agent defined in [intent.md](./intent.md).
- [x] 2.3 Update the agent how-to. Secret-alert handling and its guide were removed from scope.
- [x] 2.4 Apply the controls in [security.md](./security.md); keep CI and Dependabot policy unchanged.
- [x] 2.5 Use the `write-tests` skill for any executable behaviour introduced by implementation. For prompt-only changes, use supervised scenarios in [test-cases.md](./test-cases.md), not static prompt-string tests. No executable application behaviour was introduced; live agent scenarios remain pending.
- [x] 2.6 Run existing Markdown checks on changed documentation and validate profile YAML. Record exact commands and results.
- [ ] 2.7 Run available VS Code scenarios in an isolated environment. Record cloud and access-dependent scenarios as pending where unavailable.
- [ ] 2.8 Prepare the repository PR template only when requested. Require a real Azure Boards reference and an accepted branch route. Do not stage, commit or publish without permission.

## 3. PR 1: Post-Merge Pilot Gate

- [ ] 3.1 With maintainer approval, verify GitHub discovery from the default branch and run non-sensitive tasks for the consolidated profile.
- [ ] 3.2 Confirm private-feed access, alert read permissions and required Azure DevOps evidence without widening token access.
- [ ] 3.3 Record outcomes and resolve [ASSUME-004](../../assumptions/ASSUME-004-agent-runtime-access.md). Do not describe the workflow as fully verified before these checks pass.

## 4. Future Work, Not Authorised

Automatic dispatch, schedules, broader scanner coverage or merge automation require a separate proposal, threat assessment and approval after the manual pilot.

## 5. Local Validation Results

The following results describe the original three-profile version, before the approved consolidation. They are historical, not verification of the revised profile. Validation used a session-local Node 22 runtime because Node and npm were not on PATH. No system configuration or dependency manifest changed.

| Check | Result |
| :--- | :--- |
| `npm.cmd --prefix docs ci --ignore-scripts --no-audit --no-fund` | Passed; restored locked documentation dependencies without lifecycle scripts. |
| `npm.cmd --prefix docs run build` | Passed; Eleventy wrote 263 files. |
| `npm.cmd --prefix docs test` | Blocked by existing Windows launcher behaviour: 12 passed, 11 cancelled. Build hooks use an extensionless `.bin/eleventy` executable and fail with `spawnSync ... ENOENT`. |
| `markdownlint-cli2` v0.22.1, with repository rules and the 14 changed Markdown files | Passed with zero errors. Explicit file paths included the normally excluded agent profiles. |
| YAML frontmatter, manual-selection flags, explicit tool lists, prompt limits and profile links | Passed for all three profiles. |
| Built guide, navigation and Pagefind search with the How-to guides filter | Passed against the generated site. |
| Scoped `git diff --check` | Passed. An unrelated pre-existing whitespace issue in the pipeline README was left unchanged. |
| Git visibility | All three agent profiles are unignored after the user-approved narrow exception. Other local changes were preserved. |

These checks do not prove agent behaviour or live host discovery. Steps 2.7 and 3.1 to 3.3 remain open. No commit, push or PR was made.

## 6. Consolidation Validation

The user approved one remediation agent and a human secret-alert guide on 2026-12-23. Profile count fell from three to one. The shared workflow handles failed PRs and actionable alerts; routine passing upgrades need no edits.

- Profile YAML, explicit non-secret tools, manual-selection flags, prompt limit and local links passed. Exactly one profile remains and is visible to Git.
- `npm.cmd --prefix docs run build` passed and wrote 264 files.
- Repository-pinned `markdownlint-cli2` v0.22.1 passed for the revised Markdown documents.
- Both guides rendered, appeared in navigation and were returned by Pagefind with the How-to guides filter. Rendered guides contained no removed profile names.
- Scoped `git diff --check` passed. Unrelated local changes remain untouched.
- The full documentation suite was not rerun: the Windows launcher limitation in section 5 is unchanged. Live agent behaviour and GitHub discovery remain pending.
- No automatic merge workflow, event dispatch, commit, push or PR was added.
