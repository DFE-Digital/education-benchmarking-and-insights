---
title: "Release 00040: 2026.12.0"
layout: sub-navigation
sectionKey: Reference
includeInBreadcrumbs: true
eleventyNavigation:
  key: "Release 00040: 2026.12.0"
  parent: Release Test Plans
  order: 40
---

Release Date: 16/12/2026

Release Label: 2026.12.0

## Introduction

This document outlines the approach to testing release `2026.12.0`, covering sanity, smoke, and User Acceptance Testing (UAT) activities.

This release introduces server-side rendered (SSR) charts and Attainment 8 data on the school census page, turns on Attainment 8 across secondary school pages in production, and resolves a Local Authority statistical neighbours discrepancy via an updated source file and pre-release pipeline run. It also includes December dependency updates, Terraform provider version pinning, and a code-only fix for PFI and boarding comparator sets ahead of the Academies Accounts Return (AAR) release.

## Scope

**In-scope:**

- **Secondary school pages and chart updates**
  - **School home page and school comparison page:** Attainment 8 changes were previously deployed behind a feature flag in [Release 00039](/reference/quality-and-assurance/release-test-plans/00039-release-test-plan/), whereas the school census changes were not.
  - **School census page:** Newly deployed in this release, introducing server-side rendered charts to replace the previous client-side implementation alongside Attainment 8 data, tooltips, save-as-image actions, and download updates.

- **Feature flags**
  - `Attainment8` (**Enabled**): Controls Attainment 8 changes across all pages.
  - `SchoolCensusSsrCharts` (**Enabled**): Controls the server-side rendered chart changes on the school census page.
  - `KS4ProgressBanding` and `KS4ProgressBandingSchoolHome` (**Disabled**): Turned off so Progress 8 bandings are hidden.

- **Statistical neighbours bug fix**
  - Upload the latest statistical neighbours file in pre-production and production (replacing the older file version previously used) and run the data pipeline **before** releasing `2026.12.0` to production.

**Out-of-Scope:**

- **Duplicate URN in PFI and boarding comparator sets (post-deployment pipeline run):** Deployed to production as code only; the production data pipeline will not be run after deployment so comparator sets remain unchanged until the AAR release.
- **Terraform version pinning:** Pinning Terraform providers to stable versions following the recent security incident, validated through CI/CD deployment pipelines.
- **Dependency updates:** December 2026 package updates, covered by automated CI test suites and smoke checks.
- **Annual financial data releases (CFR, BFR, AAR, S251):** Unchanged in this release.

## Test Strategy

Functional and automated regression testing were completed in lower environments. Release testing focuses on confirming the statistical neighbours data refresh, validating the secondary school UI and feature-flag changes in pre-production and production, and obtaining client UAT sign-off.

- **Sanity Testing (Pre-Prod):** Verify statistical neighbours match the updated file; confirm the target feature-flag states are applied, SSR charts render on the school census page, Attainment 8 displays and downloads accurately across the school home, census, and comparison pages, and Progress 8 bandings are hidden.
- **Smoke Testing (Pre-Prod):** Verify core user journeys, authentication, and environment stability.
- **User Acceptance Testing (Pre-Prod):** Validate the updated statistical neighbours, school census SSR charts, and Attainment 8 presentation with stakeholders in pre-production.
- **Smoke Testing (Production):** Confirm updated statistical neighbours after the pre-release pipeline run, then verify platform stability and secondary school page behaviour post-deployment with no post-deployment pipeline run triggered.

## Entry and Exit Criteria

- **Entry Criteria:**
  - The latest statistical neighbours file is uploaded and the pre-release pipeline run is completed in pre-production (and in production prior to promoting `2026.12.0`).
  - All code, configuration, and feature-flag changes are deployed and configured in pre-production.
  - Automated CI checks pass in lower environments.

- **Exit Criteria:**
  - Sanity, smoke, and UAT checks pass in pre-production with no open critical or high-severity defects.
  - Production smoke checks confirm updated statistical neighbours, expected secondary school page behaviour, and no post-deployment pipeline run.
  - Client UAT sign-off and stakeholder release approval are obtained.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Release `2026.12.0` is deployed to production before the statistical neighbours pipeline run completes. | Running the pipeline after deployment would execute the comparator-set deduplication fix and alter PFI and boarding comparator sets ahead of AAR. | Complete the statistical neighbours upload and pipeline run in pre-production and production **before** deploying `2026.12.0`, and do not run the production pipeline post-deployment. |
| A critical defect before the AAR release requires an emergency fix with a production pipeline run. | Running the production pipeline with the comparator-set fix live would update comparator sets prematurely. | Revert the PFI and boarding comparator-set fix before executing any emergency production pipeline run prior to AAR, then re-apply it for the AAR release. |
| Issues arise in production after enabling the new secondary school features or updating dependencies and Terraform providers. | Incorrect metrics or degraded page behaviour visible to users. | Complete UAT in pre-production prior to go-live; use the feature flags to switch affected features off immediately if a critical post-release issue occurs. |

## Roles and Responsibilities

- **QA Lead:** Coordinate sanity, smoke, and UAT activities, and manage test sign-off.
- **Engineer(s):** Upload the statistical neighbours file, run the pre-release pipeline, apply feature-flag changes, and support deployment.
- **Data Analyst(s):** Confirm the latest statistical neighbours file and validate the output.
- **Stakeholders:** Conduct UAT in pre-production and provide sign-off.
- **Technical Lead:** Oversee technical quality and release sequencing.
- **Project Lead:** Own the go/no-go decision.

## Test Deliverables

- Test plan document
- Pre-production sanity check results
- Smoke test results (pre-production and production)
- UAT sign-off
- Test summary report

## Approval

- **Stakeholders**
- **Project Lead**
- **QA Lead**
- **Technical Lead**

## Notes

**Release Overview:** To be completed post-release.

**Azure DevOps tickets included in this release:**

- [33918 - Dependency updates](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/33918)
- [332316 - Add Attainment 8 on census page](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/332316)
- [336066 - Duplicate URN in PFI/boarding comparator set](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/336066)
- [337269 - Terraform version pinning](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/337269)
- [337884 - Statistical neighbours different in prod](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/337884)

*(For the previously deployed Attainment 8 tickets enabled in this release, see [Release 00039](/reference/quality-and-assurance/release-test-plans/00039-release-test-plan/).)*

## Appendix

### Test Summary Report

**Summary of results:** To be completed post-release.

| Test Category           | Total Tests | Passed | Failed | Pass Rate |
|-------------------------|:-----------:|:------:|:------:|:---------:|
| Sanity Tests - Pre Prod |      -      |   -    |   -    |     -     |
| Smoke Tests - Pre Prod  |      -      |   -    |   -    |     -     |
| Smoke Tests - Prod      |      -      |   -    |   -    |     -     |
| Total                   |      -      |   -    |   -    |     -     |

**User Acceptance Testing (UAT):** To be conducted by clients/stakeholders in pre-production and recorded as an acceptance sign-off post-UAT.
