import pandas as pd

from pipeline import input_schemas
from pipeline.pre_processing.s251 import local_authority


def test_la_budget(la_budget: pd.DataFrame):
    """
    The pivoted data must result in reduced rows.
    """
    year = 2024
    schema = input_schemas.get_s251_budget_schema(year)

    result = local_authority._prepare_la_section_251_data(
        la_budget,
        year,
        category_column="category_of_planned_expenditure",
        column_mappings=schema.column_mappings,
        column_eval=schema.column_eval,
        column_pivot=schema.pivot.to_kwargs(),
    )

    assert len(la_budget) == 20
    assert len(result.index) == 1


def test_la_budget_year(la_budget: pd.DataFrame):
    """
    Rows with a different `time_period` must be discarded.
    """
    la_expenditure_old = la_budget.copy()
    la_expenditure_old["time_period"] = "202122"
    combined = pd.concat([la_budget, la_expenditure_old])
    year = 2024
    schema = input_schemas.get_s251_budget_schema(year)

    result = local_authority._prepare_la_section_251_data(
        combined,
        year,
        category_column="category_of_planned_expenditure",
        column_mappings=schema.column_mappings,
        column_eval=schema.column_eval,
        column_pivot=schema.pivot.to_kwargs(),
    )

    assert len(combined) == 40
    assert len(result.index) == 1
