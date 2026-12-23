"""Console summary and per table diff CSV output."""

from __future__ import annotations

import csv
import os
import re
from datetime import datetime

from .comparison import TableResult

_URN_PATTERN = re.compile(
    r"(?:^|[,(\s])URN\s*=\s*(?:'(?P<single>[^']*)'|\"(?P<double>[^\"]*)\"|(?P<bare>[^,)]*))",
    re.IGNORECASE,
)


def _sample_key(sample: dict) -> str:
    """Return a readable key, preferring the URN value when one is present."""
    key = str(sample.get("key", ""))
    match = _URN_PATTERN.search(key)
    if not match:
        return key
    value = next(group for group in match.groups() if group is not None).strip()
    return f"URN={value}" if value else key


def _example_fields(result: TableResult) -> tuple[str, str, str]:
    """Return the sampled key, actual value, and expected example."""
    for sample in result.samples:
        return (
            _sample_key(sample),
            repr(sample.get("modified", "")),
            repr(sample.get("baseline", "")),
        )
    return "", "", ""


def _reason(result: TableResult) -> str:
    reasons: list[str] = []
    if result.error:
        reasons.append("error")
    if result.missing_rows:
        reasons.append("missing rows")
    if result.extra_rows:
        reasons.append("extra rows")
    if result.mismatched_cells:
        reasons.append("mismatched values")
    if result.schema_only_columns:
        reasons.append("schema differences")
    if not reasons:
        return "none"
    return ", ".join(reasons)


def write_reports(results: list[TableResult], report_dir: str) -> str | None:
    """Write one CSV per table that has differences or an error. Returns the
    output directory, or None if there was nothing to write."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = os.path.join(report_dir, f"run-{stamp}")
    created = False
    for result in results:
        if result.status == "PASS":
            continue
        if not created:
            os.makedirs(out_dir, exist_ok=True)
            created = True
        path = os.path.join(out_dir, result.table.replace(".", "_") + ".csv")
        with open(path, "w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["diff_type", "key", "column", "baseline", "modified"])
            if result.error:
                writer.writerow(["ERROR", "", "", result.error, ""])
            for column in result.schema_only_columns:
                writer.writerow(["SCHEMA_COLUMN", "", column, "", ""])
            for sample in result.samples:
                writer.writerow(
                    [
                        sample["diff_type"],
                        sample["key"],
                        sample["column"],
                        sample["baseline"],
                        sample["modified"],
                    ]
                )
    return out_dir if created else None


def print_summary(
    results: list[TableResult],
    out_dir: str | None,
    baseline_name: str,
    modified_name: str,
) -> None:
    modified_header = f"example value {modified_name}"
    baseline_header = f"example value {baseline_name}"
    header = (
        f"{'Table':<45} {'Status':<7} {'base':>8} {'mod':>8} "
        f"{'missing':>8} {'extra':>8} {'mism':>6}  {'reason':<35} "
        f"{'key/URN':<35} {modified_header:<24} {baseline_header:<24}"
    )
    print()
    print(header)
    print("-" * len(header))
    for result in sorted(results, key=lambda r: r.table):
        reason = _reason(result)
        key, actual, expected = _example_fields(result)
        print(
            f"{result.table:<45} {result.status:<7} {result.baseline_rows:>8} "
            f"{result.modified_rows:>8} {result.missing_rows:>8} {result.extra_rows:>8} "
            f"{result.mismatched_cells:>6}  {reason:<35} {key:<35} "
            f"{actual:<24} {expected:<24}"
        )
    total = len(results)
    passed = sum(1 for r in results if r.status == "PASS")
    failed = sum(1 for r in results if r.status == "FAIL")
    errored = sum(1 for r in results if r.status == "ERROR")
    print("-" * len(header))
    print(f"{passed}/{total} PASS, {failed} FAIL, {errored} ERROR")
    if out_dir:
        print(f"Diff details written to: {out_dir}")
