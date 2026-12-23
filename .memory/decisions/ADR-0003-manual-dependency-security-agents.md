---
id: ADR-0003
title: "Manual dependency and security agents"
component: ".github/agents"
domain: "maintenance"
tags: ["agents", "dependabot", "security"]
status: "superseded by ADR-0004"
created: 2026-12-23
updated: 2026-12-23
---

**Feature:** Dependency and security agents

**Date:** 2026-12-23

**Deciders:** Repository maintainer, approval pending
**Status:** Superseded by ADR-0004

## Context

The maintainer requested agent definitions for Dependabot upgrades and security alerts, usable in GitHub and VS Code. Existing holds, private feeds and Azure DevOps CI constrain safe execution.

## Options Considered

1. Manually selected repository profiles.
2. Event-driven GitHub Actions with automated agent dispatch.

## Evaluation

### Option 1: Manual Profiles

Selection is explicit and requires no new event credentials. A maintainer must supply each task and review its results.

### Option 2: Event-Driven Dispatch

Dispatch can reduce manual work but adds credential, untrusted-event, duplicate-work and CI integration risks before runtime access is verified.

## Decision

Propose three manual `.agent.md` profiles with separate dependency, security remediation and secret-triage scopes. Do not add event automation. Require human merge and secret rotation.

## Consequences

### Positive

The first increment is small and preserves existing policy.

### Negative

Profiles are not permission enforcement. Host access and isolated execution still need verification. GitHub discovery requires an authorised default-branch merge.
