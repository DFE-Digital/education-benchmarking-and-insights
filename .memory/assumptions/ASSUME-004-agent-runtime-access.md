---
id: ASSUME-004
title: "Agent runtime access"
component: ".github/agents"
domain: "maintenance"
tags: ["agents", "security", "ci", "dependencies"]
status: "unresolved"
created: 2026-12-23
updated: 2026-12-23
---

## Assumption

Approved GitHub and VS Code runtimes can obtain enough non-secret alert, package-feed and CI evidence to prepare reviewed fixes without broader credentials.

## Context

The [proposal](../specs/dependency-security-agents/proposal.md) requires private-feed restoration and Azure DevOps validation for some modules. Repository files do not establish live Copilot entitlement, tool availability, alert permissions, branch protection or runner access.

## Resolution

Unresolved. A maintainer must verify each prerequisite in the post-merge pilot. Record unavailable access as blocked. Do not treat this assumption as authority to grant permissions.
