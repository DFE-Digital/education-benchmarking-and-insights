"""Command line options parsing and validation (no configuration file)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field


@dataclass
class Options:
    baseline: str | None = None
    modified: str | None = None
    env: str | None = None
    label: str = "default"
    snapshot_dir: str = ".snapshots"
    tables: list[str] = field(default_factory=list)
    exclude_tables: list[str] = field(default_factory=list)
    global_ignore: set[str] = field(default_factory=set)
    table_ignore: dict[str, set[str]] = field(default_factory=dict)
    runids: list[str] = field(default_factory=list)
    keys: dict[str, list[str]] = field(default_factory=dict)
    filters: dict[str, str] = field(default_factory=dict)
    tolerance: float = 0.0
    report_dir: str = "reports"
    max_sample_diffs: int = 20


def _split_csv(value: str | None) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()] if value else []


def _add_scope_args(parser: argparse.ArgumentParser) -> None:
    """Flags that define which tables, rows, and columns are in scope.
    Shared by the two-env compare and the snapshot capture."""
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--tables", help="comma separated tables to compare (default: all base tables)")
    selection.add_argument("--exclude-tables", help="comma separated tables to skip (compare all others)")
    parser.add_argument(
        "--ignore-columns",
        action="append",
        default=[],
        metavar="COLS",
        help="columns to exclude. 'col' excludes from every table; 'Table.col' from that table only. Repeatable.",
    )
    parser.add_argument(
        "--runid",
        help="only compare rows with this RunId (comma separated for several), for tables that have a RunId column",
    )
    parser.add_argument(
        "--key",
        action="append",
        default=[],
        metavar="TABLE:COLS",
        help="override a table's key when auto detection is not wanted: 'Table:col1,col2'. Repeatable.",
    )
    parser.add_argument(
        "--filter",
        action="append",
        default=[],
        dest="filters",
        metavar="TABLE:PREDICATE",
        help="extra row filter applied to the data for a table: 'Table:predicate'. Repeatable.",
    )


def _scope(args) -> dict:
    """Build and validate the scope structures shared by all commands."""
    global_ignore: set[str] = set()
    table_ignore: dict[str, set[str]] = {}
    for token in getattr(args, "ignore_columns", []):
        for item in _split_csv(token):
            if "." in item:
                table, _, column = item.rpartition(".")
                table_ignore.setdefault(table.strip().lower(), set()).add(column.strip().lower())
            else:
                global_ignore.add(item.strip().lower())

    keys: dict[str, list[str]] = {}
    for token in getattr(args, "key", []):
        if ":" not in token:
            raise SystemExit(f"--key must be 'Table:col1,col2', got: {token}")
        table, _, columns = token.partition(":")
        keys[table.strip().lower()] = _split_csv(columns)

    filters: dict[str, str] = {}
    for token in getattr(args, "filters", []):
        if ":" not in token:
            raise SystemExit(f"--filter must be 'Table:predicate', got: {token}")
        table, _, predicate = token.partition(":")
        filters[table.strip().lower()] = predicate.strip()

    for table, columns in keys.items():
        excluded = table_ignore.get(table, set()) | global_ignore
        clash = [c for c in columns if c.lower() in excluded]
        if clash:
            raise SystemExit(f"key column(s) {clash} for '{table}' are also excluded; a key cannot be ignored")

    return {
        "tables": _split_csv(getattr(args, "tables", None)),
        "exclude_tables": _split_csv(getattr(args, "exclude_tables", None)),
        "global_ignore": global_ignore,
        "table_ignore": table_ignore,
        "runids": _split_csv(getattr(args, "runid", None)),
        "keys": keys,
        "filters": filters,
    }


# --- two-env compare (default command) ------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="regression",
        description=(
            "Compare data between two databases (baseline vs modified) and report "
            "unexpected differences. Order independent, configured entirely by flags."
        ),
    )
    parser.add_argument("--baseline", help="named environment for the baseline database")
    parser.add_argument("--modified", help="named environment for the modified database")
    _add_scope_args(parser)
    parser.add_argument("--tolerance", type=float, default=0.0, help="absolute numeric tolerance (default 0)")
    parser.add_argument("--report-dir", default="reports", help="directory for diff CSV output (default reports)")
    parser.add_argument("--max-sample-diffs", type=int, default=20, help="max example differences recorded per table")
    return parser


def parse_args(argv: list[str] | None = None) -> Options:
    args = build_parser().parse_args(argv)
    scope = _scope(args)
    return Options(
        baseline=args.baseline,
        modified=args.modified,
        tolerance=args.tolerance,
        report_dir=args.report_dir,
        max_sample_diffs=args.max_sample_diffs,
        **scope,
    )


# --- snapshot capture (before the pipeline run) ----------------------------

def parse_capture_args(argv: list[str]) -> Options:
    parser = argparse.ArgumentParser(
        prog="regression capture",
        description="Snapshot the selected tables of one environment before a pipeline run.",
    )
    parser.add_argument("--env", help="named environment to snapshot")
    parser.add_argument("--label", default="default", help="snapshot label, to keep separate before/after sessions (default 'default')")
    parser.add_argument("--snapshot-dir", default=".snapshots", help="directory for snapshots (default .snapshots)")
    _add_scope_args(parser)
    args = parser.parse_args(argv)
    return Options(env=args.env, label=args.label, snapshot_dir=args.snapshot_dir, **_scope(args))


# --- snapshot compare (after the pipeline run) -----------------------------

def parse_compare_args(argv: list[str]) -> Options:
    parser = argparse.ArgumentParser(
        prog="regression compare",
        description="Compare one environment's current data against a snapshot captured earlier.",
    )
    parser.add_argument("--env", help="named environment to compare against its snapshot")
    parser.add_argument("--label", default="default", help="snapshot label to compare against (default 'default')")
    parser.add_argument("--snapshot-dir", default=".snapshots", help="directory where snapshots are stored (default .snapshots)")
    parser.add_argument("--tolerance", type=float, default=0.0, help="absolute numeric tolerance (default 0)")
    parser.add_argument("--report-dir", default="reports", help="directory for diff CSV output (default reports)")
    parser.add_argument("--max-sample-diffs", type=int, default=20, help="max example differences recorded per table")
    args = parser.parse_args(argv)
    return Options(
        env=args.env,
        label=args.label,
        snapshot_dir=args.snapshot_dir,
        tolerance=args.tolerance,
        report_dir=args.report_dir,
        max_sample_diffs=args.max_sample_diffs,
    )
