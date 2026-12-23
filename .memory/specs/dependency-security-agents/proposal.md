---
title: "Dependency and security agent workflow"
component: ".github/agents"
domain: "maintenance"
tags: ["agents", "dependabot", "security", "ci"]
created: 2026-12-23
updated: 2026-12-23
---

## Intent

Add one exception-handling agent for failed Dependabot PRs and actionable dependency or code scanning alerts. Leave routine update PRs to Dependabot. Start with manual use in GitHub Copilot and VS Code. Keep review, merge, alert dismissal and credential rotation under human control.

## Scope

### In-Scope

| Deliverable | Responsibility | Limit |
| :--- | :--- | :--- |
| `.github/agents/dependency-security-remediation.agent.md` | Repair failed Dependabot PRs and resolve actionable dependency or code scanning alerts. | Preserve holds, do not duplicate routine updates, merge or dismiss alerts. |

Maintain the agent how-to under `docs/content/how-to/development-and-workflow/`. Secret-alert handling and its documentation are out of scope. Keep profile configuration as reference and workflow rationale in this proposal.

### Out-of-Scope

No automatic triggers, merge automation, new credentials, deployments, dependency upgrades, alert remediation or scanner configuration in this change. Do not change Dependabot settings or existing CI policy. Do not change unrelated local work.

## Knowledge Context

### Assumptions

[ASSUME-004](../../assumptions/ASSUME-004-agent-runtime-access.md) records unverified runtime access. There is no shared testing strategy document in `.memory`; module READMEs and documented commands must guide validation.

### Architectural Decisions

[ADR-0004](../../decisions/ADR-0004-consolidate-maintenance-remediation.md) supersedes the original three-profile design with one remediation agent. The user approved consolidation after reviewing overlap with Dependabot and later removed the secret-alert guide from scope.

## Approach

1. A maintainer selects the agent and supplies a failed Dependabot PR or actionable dependency or code scanning alert. An already-passing PR with no actionable alert needs no agent edits. Refer secret alerts to the responsible human owner without fetching their payloads.
2. The agent reads applicable `AGENTS.md` and module README guidance. It checks access, current state, existing PRs, branch state and the affected dependency graph. Missing evidence is a blocker, not a clean result.
3. Use the existing Dependabot PR where supported. Do not start a competing upgrade. For a new fix, require a real Azure Boards reference and a branch accepted by the current PR checks.
4. Read the upstream advisory and release notes as untrusted evidence. Preserve current dependency holds. Escalate major upgrades, held versions, infrastructure changes and missing fixed versions before edits.
5. Make the smallest fix and regenerate lockfiles with the repository package manager. Run documented checks for the affected module and any directly affected consumers. Do not execute untrusted package code on a shared host with credentials.
6. Prepare a draft PR or local handover, depending on host support and explicit user authority. Preserve the PR template. Report exact commands and results, unresolved risks and any unavailable CI evidence. Do not stage, commit or publish local work without permission.
7. A human reviews the diff and the required GitHub and Azure DevOps results. The human merges. The relevant scanner must confirm remediation on the target branch. A PR alone does not prove that an alert is resolved.

## Security Context

| Attribute | Value |
| :--- | :--- |
| Data sensitivity | Restricted alert metadata and private source; credential values are prohibited. |
| Execution | Manual task with least-privilege tools; no new service or token. |
| Trust boundaries | Operator, task text, repository, upstream packages, Copilot host, GitHub and Azure DevOps. |
| External writes | Only a reviewed, authorised PR workflow; no merge or alert-state writes. |

## Known Issues and Controls

| Issue | Control |
| :--- | :--- |
| Profiles do not subscribe to Dependabot or security events. | Start manually. Assess scheduled or event-driven automation separately after a pilot. |
| Existing PR checks accept listed branch prefixes but not `copilot/`. Non-Dependabot branches require `AB#<number>`. | Report the host branch limitation. Require a real work item and an approved branch route; do not invent a ticket or weaken the checks. |
| The web npm configuration uses a private Azure Artifacts feed. | Report missing access. Do not copy tokens or assume Dependabot credentials are available to Copilot. |
| Application CI uses Azure DevOps. GitHub status alone may not expose complete evidence. | Record required check names and results during the pilot. Treat missing results as blocked. |
| Dependabot has explicit compatibility holds and suppresses routine Terraform PRs. | Do not remove holds or reopen suppressed update categories without approval. |
| No pip or GitHub Actions update entry is present in the current Dependabot configuration. | Do not claim complete ecosystem coverage. Handle supplied alerts where supported and report gaps. |
| Alert access and cloud tools depend on repository policy. | Verify permissions without broadening them. Use redacted operator evidence when safe; otherwise stop. |
| Shell access can bypass a prompt-level restriction. | Profiles are guidance, not a security sandbox. Use host permissions, isolated runners and human review. |

## Delivery and Approval

One implementation PR will contain one profile, the agent how-to and focused validation. The user approved the consolidated scope on 2026-12-23. A later automation PR is not authorised by this proposal.

After the pilot, consider automatic dispatch of failed PRs and actionable alerts. Eligible passing Dependabot PR auto-merge belongs in a separate deterministic workflow with explicit eligibility and required-check policy, not this agent.

## References

- [GitHub custom agent configuration](https://docs.github.com/en/copilot/reference/custom-agents-configuration)
- [Creating repository agents](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/create-custom-agents)
- [Current Dependabot settings](../../../.github/dependabot.yml)
- [Current PR checks](../../../.github/workflows/pr-compliance-checks.yml)
- [PR template](../../../.github/pull_request_template.md)
