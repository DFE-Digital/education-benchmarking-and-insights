from collections.abc import Iterable
from typing import TypeVar

K = TypeVar("K")
V = TypeVar("V")


def evolve_schema(
    base: dict[K, V],
    *,
    removals: Iterable[K] | None = None,
    renames: dict[K, K | tuple[K, V]] | None = None,
    updates: dict[K, V] | None = None,
    additions: dict[K, V] | None = None,
) -> dict[K, V]:
    """
    Derive an evolved schema dictionary from a base dictionary in a single pass.

    Preserves existing key order, applies key (and optional value) renames,
    updates values in place, filters out removals, and appends additions.
    Fails fast on unknown keys, overlapping operations, or duplicate targets.
    """
    drop_set = set(removals or ())
    rename_map = renames or {}
    update_map = updates or {}
    add_map = additions or {}

    missing_removals = [k for k in drop_set if k not in base]
    if missing_removals:
        raise KeyError(f"Unknown removal keys: {missing_removals}")

    missing_renames = [k for k in rename_map if k not in base]
    if missing_renames:
        raise KeyError(f"Unknown rename keys: {missing_renames}")

    missing_updates = [k for k in update_map if k not in base]
    if missing_updates:
        raise KeyError(f"Unknown update keys: {missing_updates}")

    overlap = (
        (drop_set & rename_map.keys())
        | (drop_set & update_map.keys())
        | (rename_map.keys() & update_map.keys())
    )
    if overlap:
        raise ValueError(
            f"Overlapping schema operations for keys: {sorted(overlap, key=str)}"
        )

    out: dict[K, V] = {}
    for k, v in base.items():
        if k in drop_set:
            continue
        if k in rename_map:
            target = rename_map[k]
            new_k, new_v = target if isinstance(target, tuple) else (target, v)
            if new_k in out:
                raise ValueError(f"Duplicate target key from rename: {new_k!r}")
            out[new_k] = new_v
        elif k in update_map:
            out[k] = update_map[k]
        else:
            out[k] = v

    for k, v in add_map.items():
        if k in out:
            raise ValueError(f"Addition key already exists in schema: {k!r}")
        out[k] = v

    return out
