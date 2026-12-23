# Data Regression Testing Suite

A lightweight, ad hoc tool for a Data QA Engineer to check that a data pipeline change has not altered the data at the database level. It compares a baseline database (data from the existing pipeline) against a modified database (data from the improved pipeline) and reports any unexpected differences, while letting you exclude changes that are expected.

It is run locally, on demand. In the examples below, `preprod` is the baseline and `test` is the modified environment. Reports are written locally and are not committed. The suite lives in the repository so that anyone on the team can run it.

## How it works

- Comparison is order independent: rows are matched by key, so row order never matters.
- The key is taken from the table's primary key automatically, or from a `--key` override, or, when there is no key, whole rows are compared as a set.
- Only the tables you choose are compared, and any columns you exclude are dropped before comparison, so expected differences do not cause failures.
- A `RunId` filter lets you compare only the rows for a given run (for example 2026), for tables that have a `RunId` column.

## Prerequisites

- Python 3.11 or later.
- Poetry.
- Microsoft ODBC Driver 17 or 18 for SQL Server, installed locally.

## Install

```bash
cd data-regression-tests
poetry install
```

## Configure the database connections

Connections are read from a local `.env` file, which is gitignored and must never be committed. Copy the example and fill it in:

```bash
cp .env.example .env
```

Define one entry per environment, named `CONN_<NAME>`. The `<NAME>` part, lower cased, is what you pass to `--baseline` and `--modified`:

```dotenv
CONN_TEST=DRIVER={ODBC Driver 17 for SQL Server};Server=tcp:<test-host>.database.windows.net,1433;Database=<db>;UID=<user>;PWD=<password>;Encrypt=yes;TrustServerCertificate=yes;Connection Timeout=60;
CONN_PREPROD=DRIVER={ODBC Driver 17 for SQL Server};Server=tcp:<preprod-host>.database.windows.net,1433;Database=<db>;UID=<user>;PWD=<password>;Encrypt=yes;TrustServerCertificate=yes;Connection Timeout=60;
```

Use the exact driver name reported by `pyodbc.drivers()`. Each value must start with a `DRIVER={...}` field, followed by a separate `Server=...` field. Do not put the server address inside `DRIVER`, and do not wrap the entire value in quotes. Replace every placeholder with the correct value for your environment. Keep real credentials only in the gitignored `.env` file.

## Run

There is no configuration file. Everything is a command line flag.

```bash
# all tables, auto detected keys, prompts you to pick two environments
poetry run regression

# all tables: preprod baseline vs test modified
poetry run regression --baseline preprod --modified test

# only the rows for RunId 2026 (for tables that have a RunId column)
poetry run regression --baseline preprod --modified test --runid 2026

# only specific tables
poetry run regression --baseline preprod --modified test --tables Financial,NonFinancial

# all tables except some
poetry run regression --baseline preprod --modified test --exclude-tables sysdiagrams,__RefactorLog

# all tables, ignore audit columns everywhere, and one column on one table only
poetry run regression --baseline preprod --modified test \
  --ignore-columns LoadTimestamp,BatchId \
  --ignore-columns Financial.ProviderName
```

## Options

- `--baseline <env>` and `--modified <env>`: the two named environments to compare. If omitted, you are shown the available environments and prompted to choose.
- Table selection (choose at most one; the default is all tables):
  - no option: compare all base tables.
  - `--tables A,B,C`: compare only these tables.
  - `--exclude-tables X,Y`: compare all tables except these.
- `--runid 2026` (or `--runid 2026,2025`): compare only rows with these `RunId` values, for tables that have a `RunId` column. Tables without a `RunId` column are compared in full.
- Column exclusion, repeatable:
  - `--ignore-columns colA,colB`: exclude these columns from every table.
  - `--ignore-columns Table.colA`: exclude that column from that table only.
- `--key Table:col1,col2`: override a table's key (rarely needed; the primary key is used automatically).
- `--filter Table:"<predicate>"`: an extra row filter applied identically to both databases.
- `--tolerance <n>`: absolute numeric tolerance (default 0).
- `--report-dir <dir>`: where diff CSVs are written (default `reports`).

## Interpreting the results

The console prints one row per table: `base` and `mod` row counts, `missing` (rows in baseline but not modified), `extra` (rows in modified but not baseline), and `mism` (mismatched cells on matched rows). The outcome details are split into separate columns: `reason` lists only the applicable causes (`missing rows`, `extra rows`, `mismatched values`, `schema differences`, or `error`); `key/URN` identifies the sampled difference; `example value <modified environment>` shows the modified-side value; and `example value <baseline environment>` shows the baseline-side value. Values are shown for the first sampled difference when one is available. In snapshot mode, the columns are labelled with the environment and `pre-run` or `post-run` to distinguish the two snapshots.

- PASS: no unexpected differences.
- FAIL: at least one of missing rows, extra rows, mismatched cells, or a column present on only one side.
- ERROR: the table could not be compared (for example it is missing from one database, or the primary key differs between the two databases). The reason is shown in the `reason` column.

For every table that is not PASS, a CSV is written under `reports/run-<timestamp>/<table>.csv` with columns `diff_type, key, column, baseline, modified`. Diff types are `MISSING_ROW`, `EXTRA_ROW`, `VALUE`, `SCHEMA_COLUMN`, and `ERROR`. The process exits with a non zero code if any table is not PASS, so it can gate a script if needed.

## Worked example

Compare the 2026 data in the test environment against the preprod baseline, excluding an audit column and one intentionally changed column:

```bash
poetry run regression \
  --baseline preprod --modified test \
  --runid 2026 \
  --ignore-columns LoadTimestamp,BatchId \
  --ignore-columns Financial.ProviderName
```

Read the summary: every table should be PASS. Any FAIL points to a CSV under `reports/` listing the exact rows and columns that differ, so you can decide whether the difference is expected (and should be excluded with `--ignore-columns`) or a real regression.

## Before and after a single pipeline run (snapshot mode)

Use this to confirm that a pipeline run changed only what you expect, on one environment. Before the run you capture a snapshot of the tables in scope; after the run you compare the current data against that snapshot.

```bash
# before the pipeline run: snapshot the RunId 2026 rows of specific tables on test
poetry run regression capture --env test --tables Financial,NonFinancial --runid 2026 \
  --ignore-columns LoadTimestamp,BatchId

# ... run the pipeline ...

# after the pipeline run: compare the current data against that snapshot
poetry run regression compare --env test
```

- `capture` saves one typed copy per table, plus a `meta.json` recording the scope, under `.snapshots/<env>__<label>/` (gitignored). It records exactly which tables, RunId, columns, and key were captured, so `compare` re-reads the identical scope.
- `compare` reads the current data and diffs it against the snapshot: `base` is the pre-run snapshot and `mod` is the current post-run data. So `missing` means rows the pipeline removed, `extra` means rows it added, and `mism` means changed values.
- Scope flags on `capture` are the same as the two-env compare: `--tables` / `--exclude-tables`, `--runid`, `--ignore-columns` (global or `Table.col`), `--key`, `--filter`. Comparison sensitivity (`--tolerance`) is set on `compare`.
- Run independent before/after sessions side by side with `--label <name>` (default `default`).
- Snapshots are local working files and are never committed.

## Repeating a comparison

Because every option is a flag, save a recurring comparison as a shell alias or add a target to the `Makefile`. This is easier to share and review than a configuration file.

## Troubleshooting

- "Data source name not found": the `DRIVER={...}` name does not match an installed ODBC driver. List installed drivers with `python -c "import pyodbc; print(pyodbc.drivers())"` and use the exact name (17 or 18).
- Azure SQL: ensure your client IP is allowed through the server firewall, and keep `Encrypt=yes`.
- Slow runs on large tables: narrow the scope with `--runid`, `--tables`, or `--filter`.
