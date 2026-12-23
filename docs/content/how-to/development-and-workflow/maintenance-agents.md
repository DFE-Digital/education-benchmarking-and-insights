---
title: "How to use the dependency and security remediation agent"
layout: sub-navigation
sectionKey: "How-to guides"
includeInBreadcrumbs: true
eleventyNavigation:
  key: "Maintenance Agents"
  parent: "How-to: Development & Workflow"
---

Use `dependency-security-remediation` when a Dependabot PR needs a compatibility fix or a dependency or code scanning alert needs remediation. Dependabot already creates routine upgrade PRs; this agent handles exceptions, not routine update scheduling. Human review and merge remain required. The definition does not subscribe to events or schedule work.

## Before starting

Use an approved Copilot host and an isolated runner for builds, package scripts and tests. Do not run untrusted package code on a shared workstation or with production credentials. Confirm the required GitHub alert permissions, package-feed access and Azure DevOps check visibility through approved configuration. Never paste credentials into a task.

GitHub discovers the repository profile after it is merged into the default branch. In VS Code, open the repository branch and select the profile in the Chat agent picker. Host policy can restrict discovery and tools. This profile does not configure an MCP server; GitHub read tools must already be available in the host. Missing tools or access must be reported, not silently bypassed.

## Choose an actionable task

| Task | Supply | Expected result |
| :--- | :--- | :--- |
| Failed Dependabot PR | The PR reference, failing check evidence and permitted actions. | A focused compatibility fix on the existing PR, or an explicit blocker. |
| Unresolved dependency or code scanning alert | The alert reference; a real Azure Boards reference for a new non-Dependabot PR. | A focused fix and validation, or escalation when no safe fix is established. |
| Already-passing upgrade with no actionable alert | No agent task is needed. | Continue the normal Dependabot review and merge process. |

The profile has edit and execution tools plus selected read-only GitHub tools. Tool lists and prompts do not replace host permissions or isolation. Secret alerts are out of scope and must go to the responsible human owner through the approved private incident process.

## Request and review the work

1. Confirm that another PR or maintainer is not already handling the same dependency or alert.
2. Select the profile and supply one reference. State whether the agent may make local changes or use the host's draft-PR workflow. Staging, committing, publishing and PR creation need explicit authority.
3. Review its scope and proposed checks before edits. Require escalation for held versions, major upgrades, infrastructure changes or changes to security controls.
4. Check the handover headings: `Status`, `Evidence`, `Changes`, `Validation`, `Risks` and `Next action`. Require exact commands, working directories, results and reasons for checks not run. `ready-for-review` is not permission to merge.
5. Verify the tested head still matches the PR. Review the diff, the repository PR template and all required GitHub and Azure DevOps evidence. Do not accept missing checks as passing.
6. Merge through the normal human review process. For security fixes, verify the relevant target-branch scan confirms remediation. Keep alert dismissal and secret rotation under authorised human control.

Example dependency task:

```text
Diagnose the failing checks on Dependabot PR <PR-number> in this repository.
Prepare a minimal local compatibility fix. Do not commit, push or merge.
Run documented checks only in the approved isolated runner.
Report blocked checks and preserve all current dependency holds.
```

Example security task:

```text
Assess code scanning alert <alert-number> in this repository.
Work item: AB#<real-work-item-number>.
Prepare a focused local fix and regression validation for human review.
Do not dismiss the alert, disable a rule, commit or publish.
```

Do not submit secret alerts to the remediation agent.

## Select validation for the change

Use current module guidance and package scripts rather than a fixed command for every upgrade.

| Affected area | Start with | Additional evidence |
| :--- | :--- | :--- |
| Platform NuGet | The unit-test filter in the [Platform README](https://github.com/DFE-Digital/education-benchmarking-and-insights/blob/main/platform/README.md). | Applicable API functional tests and consumer compatibility. |
| Web | The unit and integration test commands in the [Web README](https://github.com/DFE-Digital/education-benchmarking-and-insights/blob/main/web/README.md). | Build frontend assets for frontend changes; run relevant end-to-end and accessibility checks. |
| Front-end components | `npm run lint`, `npm test -- --runInBand` and `npm run build`, from that module. | Chart image rendering and the consuming web app, where affected. |
| Python pipeline | `make unit-test`, from `data-pipeline`, as documented in its README. | Relevant end-to-end checks with approved local services and non-sensitive data. |
| Documentation | `npm test` and `npm run build`, from `docs`. | Rendered page, navigation and search visibility. |
| Chart rendering, shutter, database or Terraform | The affected module README, package scripts and pipeline definition. | Appropriate consumer checks. Infrastructure changes require approval; never apply Terraform or run migrations against a deployed environment. |

Preserve central NuGet versions, existing package-manager lockfiles and private-feed boundaries. Do not fix peer conflicts by disabling checks. The component package feeds the web app through Azure Artifacts, so a component-only green result may not establish consumer compatibility.

## Resolve workflow blockers

- **Branch and ticket policy:** Current PR checks do not accept `copilot/`. New non-Dependabot PRs need a real `AB#<number>` reference. If the host cannot use an accepted branch route, stop for a maintainer decision. Do not invent a ticket or change policy.
- **Private feed:** Dependabot's Azure Artifacts credentials are not automatically available to Copilot. A failed restore blocks validation. Configure access outside the conversation.
- **Incomplete CI evidence:** Application pipelines run in Azure DevOps. Confirm required results rather than relying only on a GitHub summary.
- **Dependency holds:** Preserve ignore rules and compatibility holds in the Dependabot configuration. Routine Terraform update PRs are currently suppressed. A security fix that crosses a hold needs approval.
- **Coverage:** The current Dependabot configuration has no pip or GitHub Actions update entry. This profile does not enable missing ecosystems, code scanning or secret scanning.
- **Unavailable alert tools:** Read-only GitHub MCP tools depend on host configuration and permissions. Redacted operator evidence can support analysis but cannot prove live alert state or remediation.

## Introduce automation after a pilot

Start with manual exception handling. Verify the profile, access limits, required CI evidence, duplicate detection and blocked outcomes before proposing automated dispatch.

| Stage | Recommendation | Gate |
| :--- | :--- | :--- |
| Intake | Consider routing failed Dependabot checks and actionable non-secret alerts to this agent. | Explicit approval, trusted event validation, deduplication and limited concurrency. |
| Fix preparation | Consider automatic compatibility and security draft fixes within approved scope. | Isolated runners, minimal credentials, complete module and consumer checks, and human review. |
| Dependabot auto-merge | Design a separate deterministic workflow for eligible passing PRs, not an agent responsibility. | Explicit eligibility policy, branch protection and all required current-head GitHub and Azure DevOps checks. |
| Alert dismissal | Keep under human control. | Require scanner evidence and a justified resolution. |
| Secret alerts | Remain outside this agent's scope. | No agent credential retrieval, validation or rotation. |

No automatic stage is enabled by this definition. Before adding one, assess event permissions, cost and retry limits, PR ownership, branch policy and Azure DevOps status integration. Never execute untrusted PR code in a privileged `pull_request_target` job.

Follow the existing [Dependabot process](/how-to/development-and-workflow/dependabot/) for prioritisation, review and post-merge monitoring.
