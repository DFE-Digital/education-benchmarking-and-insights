---
title: Data Regression Testing
layout: sub-navigation
sectionKey: Reference
includeInBreadcrumbs: true
eleventyNavigation:
  key: QA Data Regression Testing
  parent: Quality & Assurance
  order: 8
---

This page gives a high-level overview of the data regression testing suite, which confirms that data pipeline changes do not alter the data at the database level. Full setup and the complete command reference live with the tool, in its project README.

## Purpose

When the data pipeline is changed (a performance improvement, refactor, or bug fix), the output data should normally stay the same, except for differences that are explicitly expected. The data regression suite compares database data and reports any unexpected changes, so a pipeline change can be reviewed and signed off with confidence.

## When to use it

- Validating a pipeline change: compare the data produced by the updated pipeline against the data from the unchanged pipeline.
- Checking a single pipeline run end to end: snapshot the data before the run and compare afterwards, to see exactly what changed.

## What it does

- Order independent comparison: rows are matched by key (the primary key, an override, or a whole-row set comparison), so row ordering never causes a false difference.
- Configurable scope: compare all tables, a chosen subset, or all tables except some; exclude columns globally or per table where differences are expected; and restrict to a given RunId.
- Clear results: a PASS, FAIL, or ERROR per table, with per-table CSV files listing the exact rows and columns that differ.

## Two modes

- **Two environment comparison:** compares the same tables across two databases, for example a baseline environment (existing pipeline) against a modified environment (improved pipeline).
- **Before and after a single run:** captures a snapshot of the selected tables on one environment before the pipeline runs, then compares the current data against that snapshot afterwards.

## How it runs

It is a lightweight command line tool, run locally and ad hoc by a Data QA Engineer. It is not part of continuous integration. Connection strings are kept only in a local, gitignored file, and reports and snapshots are generated locally and never committed.

## Full documentation

Prerequisites, database connection setup, the full command reference, worked examples, and how to interpret the results are maintained with the tool in [`data-regression-tests/README.md`](https://github.com/DFE-Digital/education-benchmarking-and-insights/blob/main/data-regression-tests/README.md).
