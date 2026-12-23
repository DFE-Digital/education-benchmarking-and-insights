# Agent Guidance: Data Regression Testing Suite

Target audience: AI agents. Human developers should read `README.md` in this folder.

## What this module is

A lightweight, ad hoc, local command line tool that compares a baseline database against a modified database and reports unexpected differences. It is used to confirm that data pipeline changes have not altered the data at the database level. It is not a service and is not part of continuous integration.

## Mandates

- Follow the root `AGENTS.md`. Use UK English, no em dashes, and no horizontal rules in documentation.
- Never log, print, or commit secrets. Connection strings come only from `.env`, which is gitignored. Only `.env.example` is committed.
- This tool is a testing tool and intentionally has no automated tests of its own. Do not add pytest or a test suite.
- Keep it lightweight: configuration is command line flags, not a file. Do not add a configuration file format.
- Make surgical, localized changes within this module. Do not modify other modules.
- Mirror the `data-pipeline` Python conventions that apply here: Poetry, black (line length 88), isort.

## Layout

- `src/regression/connections.py`: resolve named environments from `.env` and build engines.
- `src/regression/schema.py`: SQL Server introspection (tables, columns, primary keys).
- `src/regression/options.py`: parse and validate command line flags.
- `src/regression/comparison.py`: the order independent comparison engine.
- `src/regression/report.py`: console summary and per table diff CSVs.
- `src/regression/cli.py`: the command line entry point.

## Verifying a change

A change is complete when `poetry install` succeeds and `poetry run regression --help` works, and, where two databases are reachable, a real comparison runs and reports results.
