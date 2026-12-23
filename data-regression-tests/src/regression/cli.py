"""Command line entry point.

Three commands:
  regression [--baseline E --modified E ...]   compare two environments (default)
  regression capture --env E ...               snapshot one environment (before a pipeline run)
  regression compare --env E ...               diff current data against that snapshot (after)
"""

from __future__ import annotations

import sys

from . import snapshot
from .comparison import TableResult, compare_table
from .connections import InvalidOdbcDriverError, build_engine, load_environments
from .options import Options, parse_args, parse_capture_args, parse_compare_args
from .schema import TableName, list_base_tables


def _choose_environment(environments: dict[str, str], role: str) -> str:
    names = ", ".join(sorted(environments))
    print(f"Available environments: {names}")
    choice = input(f"Select the {role}: ").strip().lower()
    if choice not in environments:
        raise SystemExit(f"unknown environment '{choice}'")
    return choice


def _resolve_tables(opts: Options, engine) -> list[TableName]:
    all_tables = list_base_tables(engine)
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


def _setup_single_engine(opts: Options, role: str):
    """Resolve one named environment and build its engine. Returns (env, engine)."""
    environments = load_environments()
    if not environments:
        raise SystemExit(
            "no environments found. Define CONN_<NAME> entries in .env (see .env.example)."
        )
    env = opts.env.lower() if opts.env else _choose_environment(environments, role)
    if env not in environments:
        raise SystemExit(
            f"unknown environment '{env}'. Available: {', '.join(sorted(environments))}"
        )
    opts.env = env
    try:
        engine = build_engine(environments[env])
    except Exception as exc:  # noqa: BLE001 - keep connection details out of output
        if isinstance(exc, InvalidOdbcDriverError):
            raise SystemExit(str(exc)) from None
        raise SystemExit(f"database setup failed ({type(exc).__name__})") from None
    return env, engine


# --- default command: compare two environments -----------------------------


def _compare_envs(argv: list[str]) -> int:
    opts = parse_args(argv)

    environments = load_environments()
    if not environments:
        raise SystemExit(
            "no environments found. Define CONN_<NAME> entries in .env (see .env.example)."
        )

    baseline = (
        opts.baseline.lower()
        if opts.baseline
        else _choose_environment(environments, "baseline environment")
    )
    modified = (
        opts.modified.lower()
        if opts.modified
        else _choose_environment(environments, "modified environment")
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
        print_summary(results, out_dir, baseline, modified)
    finally:
        base_engine.dispose()
        mod_engine.dispose()
    return 0 if all(r.status == "PASS" for r in results) else 1


# --- capture: snapshot one environment before a pipeline run ---------------


def _capture(argv: list[str]) -> int:
    opts = parse_capture_args(argv)
    env, engine = _setup_single_engine(opts, "environment to snapshot")
    try:
        tables = _resolve_tables(opts, engine)
        if not tables:
            raise SystemExit("no tables selected to capture")
        scope = f"env='{env}', label='{opts.label}'"
        if opts.runids:
            scope += f", RunId in {opts.runids}"
        print(f"Capturing snapshot of {len(tables)} table(s): {scope}")
        meta = snapshot.capture(engine, tables, opts)
    finally:
        engine.dispose()

    print(
        f"\nSnapshot saved to {snapshot.snapshot_path(opts)} ({len(meta['tables'])} tables)."
    )
    hint = f"regression compare --env {env}"
    if opts.label != "default":
        hint += f" --label {opts.label}"
    print(f"Run the pipeline, then compare with:\n  {hint}")
    return 0


# --- compare: diff current data against the snapshot (after the run) --------


def _compare(argv: list[str]) -> int:
    opts = parse_compare_args(argv)
    env, engine = _setup_single_engine(opts, "environment to compare")

    from .report import print_summary, write_reports

    try:
        results = snapshot.compare(engine, opts)
        print(
            f"Comparing env='{env}' against snapshot (label '{opts.label}'). "
            f"'base' = pre-run snapshot, 'mod' = current post-run data."
        )
        out_dir = write_reports(results, opts.report_dir)
        print_summary(results, out_dir, f"{env} pre-run", f"{env} post-run")
    finally:
        engine.dispose()
    return 0 if all(r.status == "PASS" for r in results) else 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "capture":
        return _capture(args[1:])
    if args and args[0] == "compare":
        return _compare(args[1:])
    return _compare_envs(args)


if __name__ == "__main__":
    sys.exit(main())
