import pytest

from pipeline.input_schemas import evolve_schema


def test_evolve_schema_removals():
    base = {"a": "1", "b": "2", "c": "3"}
    res = evolve_schema(base, removals=["b"])
    assert res == {"a": "1", "c": "3"}
    assert list(res.keys()) == ["a", "c"]


def test_evolve_schema_renames_in_place():
    base = {"a": "1", "b": "2", "c": "3"}
    res = evolve_schema(base, renames={"b": "beta"})
    assert res == {"a": "1", "beta": "2", "c": "3"}
    assert list(res.keys()) == ["a", "beta", "c"]


def test_evolve_schema_tuple_renames():
    base = {"a": "1", "b": "2"}
    res = evolve_schema(base, renames={"a": ("alpha", "100")})
    assert res == {"alpha": "100", "b": "2"}


def test_evolve_schema_updates_preserves_order():
    base = {"a": "1", "b": "2", "c": "3"}
    res = evolve_schema(base, updates={"b": "200"})
    assert res == {"a": "1", "b": "200", "c": "3"}
    assert list(res.keys()) == ["a", "b", "c"]


def test_evolve_schema_additions():
    base = {"a": "1", "b": "2"}
    res = evolve_schema(base, additions={"c": "3", "d": "4"})
    assert res == {"a": "1", "b": "2", "c": "3", "d": "4"}
    assert list(res.keys()) == ["a", "b", "c", "d"]


def test_evolve_schema_all_operations_combined_without_mutating_base():
    base = {"col_a": "float", "col_b": "int", "col_c": "string"}
    snapshot = dict(base)
    res = evolve_schema(
        base,
        removals=["col_b"],
        renames={"col_a": "col_alpha"},
        updates={"col_c": "Int64"},
        additions={"col_d": "boolean"},
    )
    assert res == {"col_alpha": "float", "col_c": "Int64", "col_d": "boolean"}
    assert list(res.keys()) == ["col_alpha", "col_c", "col_d"]
    assert base == snapshot


def test_evolve_schema_unknown_removal_raises_key_error():
    with pytest.raises(KeyError, match="Unknown removal keys"):
        evolve_schema({"a": "1"}, removals=["missing"])


def test_evolve_schema_unknown_rename_raises_key_error():
    with pytest.raises(KeyError, match="Unknown rename keys"):
        evolve_schema({"a": "1"}, renames={"missing": "b"})


def test_evolve_schema_unknown_update_raises_key_error():
    with pytest.raises(KeyError, match="Unknown update keys"):
        evolve_schema({"a": "1"}, updates={"missing": "2"})


@pytest.mark.parametrize(
    "kwargs",
    [
        {"removals": ["a"], "renames": {"a": "x"}},
        {"removals": ["a"], "updates": {"a": "2"}},
        {"renames": {"a": "x"}, "updates": {"a": "2"}},
    ],
)
def test_evolve_schema_overlapping_operations_raise_value_error(kwargs):
    with pytest.raises(ValueError, match="Overlapping schema operations"):
        evolve_schema({"a": "1", "b": "2"}, **kwargs)


def test_evolve_schema_duplicate_rename_target_raises_value_error():
    with pytest.raises(ValueError, match="Duplicate target key from rename"):
        evolve_schema({"a": "1", "b": "2"}, renames={"a": "x", "b": "x"})


def test_evolve_schema_addition_collision_raises_value_error():
    with pytest.raises(ValueError, match="Addition key already exists"):
        evolve_schema({"a": "1"}, additions={"a": "2"})
