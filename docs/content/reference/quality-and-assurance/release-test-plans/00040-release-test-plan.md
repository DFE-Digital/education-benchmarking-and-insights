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

This release completes the Attainment 8 enhancements for Key Stage 4 (KS4) secondary schools by adding Attainment 8 performance data to the benchmark pupil and workforce data (census) page and turning the `Attainment8` feature flag ON in production across the school homepage, benchmark pupil and workforce data (census) page, and benchmark spending page (surfacing the underlying changes first shipped behind an inactive flag in [Release 00039](/reference/quality-and-assurance/release-test-plans/00039-release-test-plan/)).

Prior to releasing `2026.12.0` to production, this release also addresses a production bug where Local Authority statistical neighbours differed because an older version of the source file had been used (`337884`). The latest version of the statistical neighbours file will be uploaded in pre-production and production and the data pipeline will be run **before** deploying `2026.12.0` to production.

The code release additionally includes December 2026 dependency updates, Terraform provider version pinning following the recent Terraform security incident, and a data pipeline bug fix for duplicate URNs in Private Finance Initiative (PFI) and boarding school comparator sets (`336066`). Once `2026.12.0` is deployed to production, no post-deployment production data pipeline run will be executed so that existing PFI and boarding comparator sets remain unchanged until the upcoming Academies Accounts Return (AAR) data release.

## Scope

**In-scope:**

- **Attainment 8 for secondary schools (census page and production enablement)**
  - Surface Attainment 8 data, server-side rendered (SSR) charts (`SchoolCensusSsrCharts`), tooltips, save-as-image actions, and data download columns on the benchmark pupil and workforce data (census) page. ([332316](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/332316))
  - Enable the `Attainment8` feature flag in pre-production and production so Attainment 8 data and data-source notes are visible across the school homepage, benchmark pupil and workforce data (census) page, and benchmark spending page.

- **Statistical neighbours bug fix (file update and pre-release pipeline run)**
  - Upload the latest version of the statistical neighbours file in pre-production and production (replacing the older file version previously used) and execute the data pipeline run **before** releasing `2026.12.0` to production, confirming the updated statistical neighbours are reflected on the service. ([337884](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/337884))

**Out-of-Scope:**

- **Duplicate URN in PFI and boarding comparator sets (post-deployment production pipeline execution).** The data pipeline fix to deduplicate school URNs in PFI and boarding comparator sets has been validated in lower environments and will be deployed to production as code only. No production data pipeline run will be executed *after* `2026.12.0` is deployed to production, as doing so would regenerate comparator sets ahead of schedule; comparator sets will be updated as part of the AAR release. ([336066](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/336066))
- **Infrastructure (Terraform version pinning).** Pinning Terraform providers to stable versions and suppressing routine Dependabot Terraform version-update pull requests following the Terraform security incident. Validated via CI/CD infrastructure pipelines rather than functional UI testing. ([337269](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/337269))
- **Maintenance (Dependency updates).** December 2026 dependency updates across repository modules, validated through automated CI build, unit, integration, end-to-end, and accessibility test suites, plus post-deployment smoke checks. ([33918](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/33918))
- Changes to annual financial data drops (CFR, BFR, AAR, S251), which remain unchanged in this release.

## Test Strategy

Functional validation and automated regression testing (unit, integration, accessibility, and Playwright end-to-end tests) were completed in lower environments. For this release, testing focuses on verifying the updated statistical neighbours data following the pre-release pipeline run, validating Attainment 8 behaviour across all surfaced pages in pre-production and production, obtaining stakeholder UAT sign-off, and confirming platform stability after infrastructure and dependency updates.

- **Sanity Testing (Pre-Prod):** Confirm the data pipeline run with the latest statistical neighbours file completed and verify Local Authority statistical neighbours match the updated file (`337884`); confirm `Attainment8` and `SchoolCensusSsrCharts` feature flags are enabled and verify Attainment 8 scores, bandings, filters, charts, tooltips, image downloads, CSV downloads, and data-source references across the school homepage, benchmark pupil and workforce data (census) page, and benchmark spending page.
- **Smoke Testing (Pre-Prod):** Verify core user journeys, DfE Sign-in authentication, and overall stability of the pre-production environment following dependency and Terraform updates.
- **User Acceptance Testing (Pre-Prod):** Coordinate with stakeholders in pre-production to validate the updated statistical neighbours and Attainment 8 presentation and data accuracy across the school homepage, census page, and benchmark spending page prior to production release.
- **Smoke Testing (Production):** Confirm the pre-release statistical neighbours pipeline run updated statistical neighbours accurately in production prior to code promotion (`337884`), then perform post-deployment checks after releasing `2026.12.0` to confirm platform availability, verify Attainment 8 is active across the school homepage, census page, and benchmark spending page, and confirm no further production data pipeline run is triggered.

## Entry and Exit Criteria

- **Entry Criteria:**
  - The latest version of the statistical neighbours file has been uploaded in pre-production and the data pipeline run has completed.
  - All code, Terraform configuration, and dependency changes for the release are completed and deployed to the pre-production environment.
  - Automated CI checks (build, unit, integration, end-to-end, accessibility, and Terraform validation) pass in lower environments.
  - The `Attainment8` and `SchoolCensusSsrCharts` feature flags are enabled in pre-production, with KS4 Attainment 8 data available in the pre-production database.
  - Prior to deploying `2026.12.0` to production, the latest statistical neighbours file has been uploaded in production and the production data pipeline run (using the existing pre-`2026.12.0` pipeline version) has completed successfully.

- **Exit Criteria:**
  - Pre-production sanity checks confirm statistical neighbours match the latest file (`337884`) and Attainment 8 data renders and downloads accurately across the school homepage, census page, and benchmark spending page.
  - Production verification confirms statistical neighbours are updated from the pre-release pipeline run before `2026.12.0` code is promoted, and no post-deployment pipeline run is executed afterwards.
  - All planned sanity, smoke, and UAT activities are executed and pass.
  - No critical or high-severity defects remain open.
  - Client UAT sign-off is obtained in pre-production, and stakeholders confirm readiness to release `2026.12.0` and enable `Attainment8` in production.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Release `2026.12.0` (which includes comparator-set deduplication fix `336066`) is deployed to production *before* the statistical neighbours (`337884`) data pipeline run is executed. | Running the production data pipeline after `2026.12.0` is deployed would execute `336066` and prematurely recalculate PFI and boarding comparator sets ahead of the planned AAR release. | Strictly enforce release sequencing: upload the latest statistical neighbours file and complete the data pipeline run in pre-production and production **before** releasing `2026.12.0` to production, and do not trigger any production pipeline run after `2026.12.0` is deployed. |
| A critical defect arises after `2026.12.0` deployment and before the AAR release that requires an emergency fix and a production data pipeline run whilst bug fix `336066` is live in production. | Running the production data pipeline with `336066` deployed would recalculate and alter PFI and boarding comparator sets ahead of the AAR release. | If a critical defect requires a production pipeline run before the AAR release, revert fix `336066` prior to running the pipeline, then re-introduce `336066` for the AAR release. |
| Critical display or data issues are identified after turning on the `Attainment8` feature flag across the school homepage, census page, and benchmark spending page. | Incorrect or unexpected Attainment 8 metrics visible to secondary school users in production. | Complete full sanity checks and stakeholder UAT across all three pages in pre-production before enabling the flag in production; retain the `Attainment8` feature flag so the feature can be switched off immediately if a critical issue occurs post-release. |
| December dependency updates (`33918`) or Terraform provider version pinning (`337269`) introduce unexpected runtime regressions or infrastructure deployment failures. | Pipeline deployment failure or degraded behaviour in unrelated platform or web journeys. | Validate Terraform plans and full automated test suites in CI and pre-production prior to production promotion, followed by post-deployment smoke tests on core user journeys. |

## Roles and Responsibilities

- **QA Lead:** Coordinate sanity, smoke, and UAT activities, and manage overall test sign-off.
- **Engineer(s):** Upload the updated statistical neighbours file, execute the pre-release pipeline run in pre-production and production prior to deploying `2026.12.0`, support deployment and feature-flag configuration, investigate defects, and confirm no post-deployment production pipeline run is triggered.
- **Data Analyst(s):** Confirm the latest statistical neighbours file version and validate statistical neighbours output.
- **Stakeholders:** Conduct UAT in pre-production and provide acceptance sign-off.
- **Technical Lead:** Oversee technical quality, Terraform provider pinning, and strict pre-release pipeline sequencing ahead of AAR.
- **Project Lead:** Own the go/no-go release decision.

## Test Deliverables

- Test plan document
- Pre-production sanity check results (updated statistical neighbours from pre-release pipeline run; Attainment 8 across school homepage, census page, and benchmark spending page)
- Smoke test results (pre-production and production)
- UAT results and client sign-off
- Test summary report

## Approval

- **Stakeholders**
- **Project Lead**
- **QA Lead**
- **Technical Lead**

## Notes

**Release Overview:**

This release uploads the latest statistical neighbours file and executes a pre-release data pipeline run in pre-production and production (`337884`) **before** promoting `2026.12.0` to production. It then deploys `2026.12.0` to enable Attainment 8 across the school homepage, benchmark pupil and workforce data (census) page, and benchmark spending page in production (`332316`), apply December dependency updates (`33918`) and stable Terraform provider version pinning (`337269`), and ship the PFI/boarding comparator-set deduplication fix (`336066`) without running the production pipeline post-deployment prior to AAR.

**Azure DevOps tickets included in this release:**

- [33918 - Dependency updates](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/33918)
- [332316 - Add Attainment 8 on census page](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/332316)
- [336066 - Duplicate URN in PFI/boarding comparator set](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/336066)
- [337269 - Terraform version pinning](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/337269)
- [337884 - Statistical neighbours different in prod](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/337884)

**Related Attainment 8 tickets previously deployed behind a disabled feature flag in [Release 00039](/reference/quality-and-assurance/release-test-plans/00039-release-test-plan/) and enabled in this release:**

- [329689 - Data set up for Attainment 8 for secondary schools](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/329689)
- [329776 - API changes required for Attainment 8](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/329776)
- [331153 - Create new columns in nonfinancial and LA-nonfinancial tables](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/331153)
- [331340 - Add Attainment 8 scores on school homepage and change to data sources page](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/331340)
- [331535 - Add Attainment 8 to benchmark spending page](https://dfe-ssp.visualstudio.com/s198-DfE-Benchmarking-service/_workitems/edit/331535)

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
