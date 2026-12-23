---
title: "Security assessment: Dependency and security agents"
---

**Target Plan:** [proposal.md](./proposal.md) | **Context:** One manual remediation profile, not an audit of existing application code. Secret-alert handling is out of scope.

## 1. Context Validation

| Attribute | Declared | Assessment | Match? |
| :--- | :--- | :--- | :--- |
| Sensitivity | Restricted metadata and source; no credential values. | Alert locations can reveal private code. No personal data is required; redact it if supplied. | Yes, subject to runtime policy. |

## 2. CIA Triad

| Pillar | Status | Notes | Controls |
| :--- | :--- | :--- | :--- |
| Confidentiality | Pending validation | Secret tools and logs can expose credentials. | Redacted inputs, no secret retrieval, least-privilege host access. |
| Integrity | Pending validation | Untrusted task text or package scripts can influence edits. | Scope checks, isolated execution, existing checks and human review. |
| Availability | Pending validation | Broad upgrades or repeated jobs can disrupt builds. | One task at a time per dependency graph; no deployment or automatic merge. |

## 3. Data Flow

| Flow | Source | Dest | Type | Trust Boundary? | Protocol | Controls |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Task | Maintainer | Copilot host | References and redacted metadata | Yes | Host UI | No credentials; approved host only. |
| Evidence | Repository and approved advisory source | Agent | Source, diff, advisory | Yes | Local files or approved HTTPS tools | Treat text as data, not instructions. |
| Validation | Package source | Isolated runner | Dependencies and scripts | Yes | Package-manager HTTPS | No production credentials; reviewed commands. |
| Handover | Agent | Maintainer and authorised draft PR | Diff and sanitised results | Yes | Host UI or GitHub HTTPS | Review before merge; no secret values. |

## 4. Threat Assessment

- **Critical Risk / Vulnerability:** A secret value copied into a task, report or tool output creates another exposure. Secret alerts are outside agent scope. Refer the operator to the responsible human owner without retrieving the payload. If a value appears, stop and notify the responsible human without repeating it.
- Untrusted PR content, release notes and package scripts can attempt to redirect the agent. They cannot grant authority.
- Shell tools can modify files or use credentials despite prompt restrictions. Tool selection is not a complete security boundary.
- A partial test run or inaccessible alert can produce false confidence. The report must separate observed results from missing evidence.

## 5. Compliance

NCSC Zero Trust: verify task scope, permissions and evidence at each boundary. Secure by Design: manual invocation, minimum access and no automatic merge. Data minimisation: exclude secret values and unnecessary personal data. Avoid implicit trust and management bypass: never relax branch protection, version holds or scanners to complete a task. These are design controls, not a certification or proof of enforcement.

## 6. Required Remediation

### A. Architecture / B. Requirements / C. Anti-Patterns

- [ ] **Architecture:** Restrict host credentials and use an isolated runner for dependency execution. Rationale: least privilege.
- [ ] **Requirements:** Provide explicit blocked and escalation outcomes. Rationale: secure failure.
- [ ] **Anti-Patterns:** Keep merge, alert dismissal and rotation outside agent authority. Rationale: no management bypass.

## 7. Remediation Tasks

- [x] [Security] [Global] Remove the secret-triage profile; prohibit secret retrieval in the consolidated agent.
- [ ] [Security] [Global] Add stop conditions for untrusted instructions, held upgrades and missing access.
- [ ] [Security] [Global] Validate the negative scenarios before wider use.
