"""Command line entry point: the single way to run a comparison."""

from __future__ import annotations

import sys

from .comparison import TableResult, compare_table
from .connections import InvalidOdbcDriverError, build_engine, load_environments
from .options import Options, parse_args
from .schema import TableName, list_base_tables


def _choose_environment(environments: dict[str, str], role: str) -> str:
    names = ", ".join(sorted(environments))
    print(f"Available environments: {names}")
    choice = input(f"Select the {role} environment: ").strip().lower()
    if choice not in environments:
        raise SystemExit(f"unknown environment '{choice}'")
    return choice


def _resolve_tables(opts: Options, base_engine) -> list[TableName]:
    all_tables = list_base_tables(base_engine)
    if opts.tables:
        wanted_keys = {TableName.parse(t).key for t in opts.tables}
        wanted_names = {k.split(".")[-1] for k in wanted_keys}
        return [
            t
            for t in all_tables
            if t.key in wanted_keys or t.name.lower() in wanted_names
        ]
    if opts.exclude_tables:
        excluded_keys = {TableName.parse(t).key for t in opts.exclude_tables}
        excluded_names = {k.split(".")[-1] for k in excluded_keys}
        return [
            t
            for t in all_tables
            if t.key not in excluded_keys and t.name.lower() not in excluded_names
        ]
    return all_tables


def main(argv: list[str] | None = None) -> int:
    opts = parse_args(argv)

    environments = load_environments()
    if not environments:
        raise SystemExit(
            "no environments found. Define CONN_<NAME> entries in .env (see .env.example)."
        )

    baseline = (
        opts.baseline.lower()
        if opts.baseline
        else _choose_environment(environments, "baseline")
    )
    modified = (
        opts.modified.lower()
        if opts.modified
        else _choose_environment(environments, "modified")
    )
    for role, name in (("baseline", baseline), ("modified", modified)):
        if name not in environments:
            raise SystemExit(
                f"unknown {role} environment '{name}'. Available: {', '.join(sorted(environments))}"
            )
    if baseline == modified:
        raise SystemExit("baseline and modified must be different environments")

    base_engine = None
    mod_engine = None
    try:
        base_engine = build_engine(environments[baseline])
        mod_engine = build_engine(environments[modified])
        tables = _resolve_tables(opts, base_engine)
    except Exception as exc:  # noqa: BLE001 - keep connection details out of output
        if base_engine is not None:
            base_engine.dispose()
        if mod_engine is not None:
            mod_engine.dispose()
        if isinstance(exc, InvalidOdbcDriverError):
            raise SystemExit(str(exc)) from None
        raise SystemExit(f"database setup failed ({type(exc).__name__})") from None
    if not tables:
        base_engine.dispose()
        mod_engine.dispose()
        raise SystemExit("no tables selected to compare")

    scope = f"baseline='{baseline}' vs modified='{modified}'"
    if opts.runids:
        scope += f", RunId in {opts.runids}"
    print(f"Comparing {len(tables)} table(s): {scope}")

    results: list[TableResult] = []
    for table in tables:
        try:
            results.append(compare_table(base_engine, mod_engine, str(table), opts))
        except Exception as exc:  # noqa: BLE001 - one bad table must not stop the run
            results.append(
                TableResult(
                    table=str(table),
                    status="ERROR",
                    error=f"comparison failed ({type(exc).__name__})",
                )
            )

    from .report import print_summary, write_reports

    try:
        out_dir = write_reports(results, opts.report_dir)
        print_summary(results, out_dir)
    finally:
        base_engine.dispose()
        mod_engine.dispose()
    return 0 if all(r.status == "PASS" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
