---
id: ADR-0004
title: "Consolidate dependency and security remediation"
component: ".github/agents"
domain: "maintenance"
tags: ["agents", "dependabot", "security"]
status: "accepted"
created: 2026-12-23
updated: 2026-12-23
---

## Context

The existing Dependabot configuration already schedules, groups and rebases upgrade PRs. The initial dependency and security profiles overlap. The secret-triage profile adds little beyond human incident guidance.

## Options Considered

1. Keep three profiles.
2. Use one exception-handling profile and a human secret-alert guide.

## Decision

The user approved option 2. Supersede [ADR-0003](./ADR-0003-manual-dependency-security-agents.md). Keep one manually selected `dependency-security-remediation` agent for failed Dependabot PRs and actionable dependency or code scanning alerts. Replace secret triage with a short human incident guide.

## Consequences

There is one profile rather than three and one shared fix workflow. Routine passing upgrades need no agent edits. Secret containment remains human-led. Host access, required CI evidence and live behaviour still need a pilot.

Automatic merge of eligible passing Dependabot PRs is a separate deterministic workflow, not an agent responsibility. This decision enables no event dispatch, merge automation or alert-state changes.
