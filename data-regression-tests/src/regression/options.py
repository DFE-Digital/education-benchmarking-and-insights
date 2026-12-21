"""Command line options parsing and validation (no configuration file)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field


@dataclass
class Options:
    baseline: str | None
    modified: str | None
    tables: list[str]
    exclude_tables: list[str]
    global_ignore: set[str] = field(default_factory=set)
    table_ignore: dict[str, set[str]] = field(default_factory=dict)
    runids: list[str] = field(default_factory=list)
    keys: dict[str, list[str]] = field(default_factory=dict)
    filters: dict[str, str] = field(default_factory=dict)
    tolerance: float = 0.0
    report_dir: str = "reports"
    max_sample_diffs: int = 20


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="regression",
        description=(
            "Compare data between two databases (baseline vs modified) and report "
            "unexpected differences. Order independent, configured entirely by flags."
        ),
    )
    parser.add_argument("--baseline", help="named environment for the baseline database (for example test)")
    parser.add_argument("--modified", help="named environment for the modified database (for example preprod)")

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
        help="extra row filter applied to both databases for a table: 'Table:predicate'. Repeatable.",
    )
    parser.add_argument("--tolerance", type=float, default=0.0, help="absolute numeric tolerance (default 0)")
    parser.add_argument("--report-dir", default="reports", help="directory for diff CSV output (default reports)")
    parser.add_argument("--max-sample-diffs", type=int, default=20, help="max example differences recorded per table")
    return parser


def _split_csv(value: str | None) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()] if value else []


def parse_args(argv: list[str] | None = None) -> Options:
    args = build_parser().parse_args(argv)

    global_ignore: set[str] = set()
    table_ignore: dict[str, set[str]] = {}
    for token in args.ignore_columns:
        for item in _split_csv(token):
            if "." in item:
                table, _, column = item.rpartition(".")
                table_ignore.setdefault(table.strip().lower(), set()).add(column.strip().lower())
            else:
                global_ignore.add(item.strip().lower())

    keys: dict[str, list[str]] = {}
    for token in args.key:
        if ":" not in token:
            raise SystemExit(f"--key must be 'Table:col1,col2', got: {token}")
        table, _, columns = token.partition(":")
        keys[table.strip().lower()] = _split_csv(columns)

    filters: dict[str, str] = {}
    for token in args.filters:
        if ":" not in token:
            raise SystemExit(f"--filter must be 'Table:predicate', got: {token}")
        table, _, predicate = token.partition(":")
        filters[table.strip().lower()] = predicate.strip()

    # a key column must never also be excluded
    for table, columns in keys.items():
        excluded = table_ignore.get(table, set()) | global_ignore
        clash = [c for c in columns if c.lower() in excluded]
        if clash:
            raise SystemExit(f"key column(s) {clash} for '{table}' are also excluded; a key cannot be ignored")

    return Options(
        baseline=args.baseline,
        modified=args.modified,
        tables=_split_csv(args.tables),
        exclude_tables=_split_csv(args.exclude_tables),
        global_ignore=global_ignore,
        table_ignore=table_ignore,
        runids=_split_csv(args.runid),
        keys=keys,
        filters=filters,
        tolerance=args.tolerance,
        report_dir=args.report_dir,
        max_sample_diffs=args.max_sample_diffs,
    )
