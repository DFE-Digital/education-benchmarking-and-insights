# ============================================================
# Imports
# ============================================================

import re
from pathlib import Path
import pandas as pd


# ============================================================
# Configuration
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CURRENT_FILE = PROJECT_ROOT / "data" / "current" / "CFR_2025-26_Full_Data_Workbook.xlsx"
FILE_2024_25 = PROJECT_ROOT / "data" / "2024-25" / "CFR_2024-25_Full_Data_Workbook.xlsx"
FILE_2023_24 = PROJECT_ROOT / "data" / "2023-24" / "CFR_2023-24_Full_Data_Workbook.xlsx"

#SRMA tests
#CURRENT_FILE = PROJECT_ROOT / "data" / "2024-25" / "CFR_2024-25_Full_Data_Workbook.xlsx"
#FILE_2024_25 = PROJECT_ROOT / "data" / "2023-24" / "CFR_2023-24_Full_Data_Workbook.xlsx"
#FILE_2023_24 = PROJECT_ROOT / "data" / "2022-23" / "CFR_2022-23_Full_Data_Workbook.xlsx"

PUPIL_COL = "No pupils (including dual registrations)"
#PUPIL_COL = "No pupils"
TOTAL_INCOME_COL = "Total Income: I01:I17 - E30" 
TOTAL_EXPENDITURE_COL = "Total Expenditure: (E01:E29 + E31 + E32)"


ALL_METRIC_PATTERN = r"\b(?:I|E|CI|CE|OB|B)\d+[A-Z]?\b"
INCOME_METRIC_PATTERN = r"\b(?:I|CI)\d+[A-Z]?\b"
EXPENDITURE_METRIC_PATTERN = r"\b(?:E|CE|OB|B)\d+[A-Z]?\b"

ZERO_RATE_THRESHOLD = 0.25

# Maps composite income metric names to the component codes that form them.
# When calculating "(by income)" ratios, each component is divided by the
# sum of its composite group rather than TOTAL_INCOME_COL.
# Any income metric code not listed here defaults to TOTAL_INCOME_COL.
COMPOSITE_INCOME_DEFINITIONS = {
    "Grant Funding": [
        "I01", "I02", "I03", "I04", "I05", "I06", "I07", "I15", "I16",
    ],
    "Self Generated Funding": [
        "I08A", "I08B", "I09", "I10", "I11", "I12", "I13", "I17",
    ],
}

# Maps composite expenditure metric names to the component codes that form them.
# When calculating "(by expenditure)" ratios, each component is divided by the
# sum of its composite group rather than TOTAL_EXPENDITURE_COL.
# Any expenditure metric code not listed here defaults to TOTAL_EXPENDITURE_COL.
#
# Note: E04 (Premises staff) and E06 (Catering staff) are intentionally
# absent from Staff Total and assigned to Premises and Catering Expenses
# respectively, per the CFR composite definitions.
COMPOSITE_EXPENDITURE_DEFINITIONS = {
    "Staff Total": [
        "E01", "E02", "E03", "E05", "E07", "E08", "E09", "E10", "E11", "E26",
    ],
    "Premises": [
        "E04", "E12", "E13", "E14", "E28B",
    ],
    "Catering Expenses": [
        "E06", "E25",
    ],
    "E20": [
        "E20A", "E20B", "E20C", "E20D", "E20E", "E20F", "E20G",
    ],
    "Brought-in Professional Services": [
        "E27", "E28A",
    ],
    "Community Expenditure": [
        "E31", "E32",
    ],
}

# ============================================================
# Helper Functions
# ============================================================

def load_excel(file_name):
    """Load an Excel workbook into a DataFrame."""

    try:
        df = pd.read_excel(file_name)

        print(f"Loaded {file_name}")
        print(f"Rows: {len(df):,}")
        print(f"Columns: {len(df.columns):,}")

        return df

    except Exception as e:
        raise RuntimeError(f"Failed loading {file_name}: {e}")


def create_phase_dataframes(df):
    """Split the dataset by Overall Phase."""

    phases = df["Overall Phase"].dropna().unique()

    phase_dfs = {
        phase: df[df["Overall Phase"] == phase].copy()
        for phase in phases
    }

    print("\nPhase DataFrames Created:")

    for phase, phase_df in phase_dfs.items():
        print(
            f"  {phase}: "
            f"{phase_df.shape[0]} rows, "
            f"{phase_df.shape[1]} columns"
        )

    return phase_dfs


def create_metric_totals(df: pd.DataFrame) -> pd.DataFrame:
    df_new = df.copy()

    df_new["E20"] = (
        df_new[["E20A", "E20B", "E20C", "E20D", "E20E", "E20F", "E20G"]]
        .apply(pd.to_numeric, errors="coerce")
        .sum(axis=1, min_count=1)
    )

    df_new["CE04"] = (
        df_new[["CE04A", "CE04B", "CE04C", "CE04D", "CE04E"]]
        .apply(pd.to_numeric, errors="coerce")
        .sum(axis=1, min_count=1)
    )

    return df_new

def calculate_per_pupil_metrics(df):

    df_new = df.copy()

    if PUPIL_COL not in df_new.columns:
        raise ValueError(f"Missing column: {PUPIL_COL}")

    df_new[PUPIL_COL] = pd.to_numeric(
        df_new[PUPIL_COL],
        errors="coerce"
    )

    metric_pattern = re.compile(
        ALL_METRIC_PATTERN,
        re.IGNORECASE
    )

    metric_cols = [
        col for col in df_new.columns
        if metric_pattern.search(col)
    ]

    new_cols = {}

    # Existing CFR income/expenditure metrics
    for col in metric_cols:

        df_new[col] = pd.to_numeric(
            df_new[col],
            errors="coerce"
        )

        new_cols[f"{col} (by pupil)"] = (
            df_new[col]
            / df_new[PUPIL_COL].replace(0, pd.NA)
        )

    # --------------------------------------------------------
    # Additional non-CFR columns to convert to per-pupil
    # --------------------------------------------------------

    extra_per_pupil_cols = [
        "FTE Number of teachers",
        #"No pupils (including dual registrations)",
        "No pupils",
        "% of pupils eligible for FSM",
        "% of pupils with SEN support",
        "% of pupils with EHCP",
    ]

    for col in extra_per_pupil_cols:

        if col not in df_new.columns:
            continue

        df_new[col] = pd.to_numeric(
            df_new[col],
            errors="coerce"
        )

        if col == "FTE Number of teachers":

            new_cols[f"{col} (by pupil)"] = (
                df_new[col]
                / df_new[PUPIL_COL].replace(0, pd.NA)
            )

        #elif col == "No pupils (including dual registrations)":
        elif col == "No pupils":
        
                    new_cols[f"{col} (by pupil)"] = df_new[col]
                    

        else:
            # percentage fields become proportions
            new_cols[f"{col} (by pupil)"] = (
                df_new[col] / 100
            )

    return pd.concat(
        [df_new, pd.DataFrame(new_cols, index=df_new.index)],
        axis=1
    )

def _resolve_composite_totals(df, definitions, code_extractor):
    """
    Compute a row-wise sum Series for each composite defined in `definitions`
    by locating the matching raw columns in `df`.

    Column names are matched by extracting the embedded metric code and
    checking it against each composite's component list.
    Derived columns (by pupil / by income / by expenditure / percentile)
    are excluded so only source values are summed.

    Parameters
    ----------
    df : pd.DataFrame
        The source dataframe (must contain raw metric columns).
    definitions : dict[str, list[str]]
        Mapping of composite name -> list of component metric codes.
    code_extractor : re.Pattern
        Compiled regex used to pull the metric code from a column name.

    Returns
    -------
    dict[str, pd.Series]
        Mapping of composite name -> row-wise total Series.
    """

    _DERIVED_SUFFIXES = (
        "(by pupil)",
        "(by income)",
        "(by expenditure)",
        "(percentile)",
    )

    totals = {}

    for composite_name, codes in definitions.items():

        upper_codes = {c.upper() for c in codes}
        component_cols = []

        for col in df.columns:

            if col.endswith(_DERIVED_SUFFIXES):
                continue

            # Match at the start of the column name so total/summary columns
            # like "Total Income: I01:I17 - E30" are not mistaken for "I01".
            match = code_extractor.match(col.lstrip())

            if match and match.group(0).upper() in upper_codes:
                component_cols.append(col)

        if component_cols:
            print(f"Composite '{composite_name}' denominator columns: {component_cols}")
            totals[composite_name] = (
                df[component_cols]
                .apply(pd.to_numeric, errors="coerce")
                .sum(axis=1, min_count=1)
            )

    return totals


def calculate_by_income_metrics(df):

    df_new = df.copy()

    df_new[TOTAL_INCOME_COL] = pd.to_numeric(
        df_new[TOTAL_INCOME_COL],
        errors="coerce"
    )

    # Anchor to start of column name and require a non-slash boundary after the
    # code so combined columns like "I01/2" are not mistaken for "I01".
    code_extractor = re.compile(
        r"^(?:I|CI)\d+[A-Z]?(?=$|\s|[:\-(])",
        re.IGNORECASE,
    )

    # Reverse lookup: "I01" -> "Grant Funding", "I08A" -> "Self Generated Funding", etc.
    code_to_composite = {
        code.upper(): composite_name
        for composite_name, codes in COMPOSITE_INCOME_DEFINITIONS.items()
        for code in codes
    }

    # Pre-compute each composite's row-wise total (used as the denominator)
    composite_totals = _resolve_composite_totals(df_new, COMPOSITE_INCOME_DEFINITIONS, code_extractor)

    income_pattern = re.compile(INCOME_METRIC_PATTERN, re.IGNORECASE)

    income_cols = [
        col
        for col in df_new.columns
        if income_pattern.search(col)
        and not col.endswith("(by pupil)")
    ]

    new_cols = {}

    for col in income_cols:

        df_new[col] = pd.to_numeric(df_new[col], errors="coerce")

        # Extract the metric code at the start of the column name (e.g. "I08A")
        code_match = code_extractor.match(col.lstrip())
        code = code_match.group(0).upper() if code_match else None

        # Route to composite denominator where defined; fall back to total income
        if code and code in code_to_composite and code_to_composite[code] in composite_totals:
            composite_name = code_to_composite[code]
            denominator = composite_totals[composite_name].replace(0, pd.NA)
        else:
            denominator = df_new[TOTAL_INCOME_COL].replace(0, pd.NA)

        new_cols[f"{col} (by income)"] = df_new[col] / denominator

    return pd.concat(
        [df_new, pd.DataFrame(new_cols, index=df_new.index)],
        axis=1
    )


def calculate_by_expenditure_metrics(df):

    df_new = df.copy()

    df_new[TOTAL_EXPENDITURE_COL] = pd.to_numeric(
        df_new[TOTAL_EXPENDITURE_COL],
        errors="coerce"
    )

    # Anchor to start of column name and require a non-slash boundary after the
    # code so combined columns like "E01/2" are not mistaken for "E01".
    code_extractor = re.compile(
        r"^(?:E|CE|OB|B)\d+[A-Z]?(?=$|\s|[:\-(])",
        re.IGNORECASE,
    )

    # Reverse lookup: "E01" -> "Staff Total", "E28B" -> "Premises", etc.
    code_to_composite = {
        code.upper(): composite_name
        for composite_name, codes in COMPOSITE_EXPENDITURE_DEFINITIONS.items()
        for code in codes
    }

    # Pre-compute each composite's row-wise total (used as the denominator)
    composite_totals = _resolve_composite_totals(df_new, COMPOSITE_EXPENDITURE_DEFINITIONS, code_extractor)

    exp_pattern = re.compile(EXPENDITURE_METRIC_PATTERN, re.IGNORECASE)

    exp_cols = [
        col
        for col in df_new.columns
        if exp_pattern.search(col)
        and not col.endswith("(by pupil)")
        and not col.endswith("(by income)")
    ]

    new_cols = {}

    for col in exp_cols:

        df_new[col] = pd.to_numeric(df_new[col], errors="coerce")

        # Extract the metric code at the start of the column name (e.g. "E28B")
        code_match = code_extractor.match(col.lstrip())
        code = code_match.group(0).upper() if code_match else None

        # Route to composite denominator where defined; fall back to total expenditure
        if code and code in code_to_composite and code_to_composite[code] in composite_totals:
            composite_name = code_to_composite[code]
            denominator = composite_totals[composite_name].replace(0, pd.NA)
        else:
            denominator = df_new[TOTAL_EXPENDITURE_COL].replace(0, pd.NA)

        new_cols[f"{col} (by expenditure)"] = df_new[col] / denominator

    return pd.concat(
        [df_new, pd.DataFrame(new_cols, index=df_new.index)],
        axis=1
    )


def calculate_percentiles(df):

    df_new = df.copy()

    suffixes = (
        "(by pupil)",
        "(by income)",
        "(by expenditure)"
    )

    target_cols = [
        col
        for col in df_new.columns
        if col.endswith(suffixes)
    ]

    new_cols = {}

    for col in target_cols:

        values = pd.to_numeric(
            df_new[col],
            errors="coerce"
        )

        non_null = values.dropna()
        zero_rate = (non_null == 0).mean() if len(non_null) > 0 else 0.0

        # Metrics with a high proportion of zero values use method="min" to avoid
        # tied zero values receiving artificially average percentiles.
        method = "min" if zero_rate >= ZERO_RATE_THRESHOLD else "average"

        print(f"{col}: {zero_rate:.1%} zero values, using method='{method}'")

        new_cols[f"{col} (percentile)"] = values.rank(
            method=method,
            pct=True
        )

    return pd.concat(
        [df_new, pd.DataFrame(new_cols, index=df_new.index)],
        axis=1
    )


def select_target_columns(df):

    patterns = {
        "URN": r"^URN$",
        "No pupils": r"No pupils",
        "Overall Phase": r"Overall Phase",
        "In-year Balance": r"In-year Balance",
        "Total Income": r"Total Income:",
        "Total Expenditure": r"^(?!.*In-year).*Total Expenditure",
        "Revenue Reserve": r"Revenue Reserve"
    }

    col_mapping = {}

    for short_name, pattern in patterns.items():

        matches = [
            col
            for col in df.columns
            if re.search(pattern, col, re.IGNORECASE)
        ]

        if matches:
            col_mapping[short_name] = matches[0]

    subset = df[list(col_mapping.values())].copy()

    subset = subset.rename(
        columns={v: k for k, v in col_mapping.items()}
    )

    return subset


def find_col_by_pattern(pattern, df):

    matches = [
        col
        for col in df.columns
        if re.search(pattern, col, re.IGNORECASE)
    ]

    if not matches:
        raise KeyError(
            f"No column matching pattern: {pattern}"
        )

    return matches[0]


# ============================================================
# Load Data
# ============================================================

df_2025_26 = load_excel(CURRENT_FILE)
df_2024_25 = load_excel(FILE_2024_25)
df_2023_24 = load_excel(FILE_2023_24)

df_2024_25_filtered = select_target_columns(df_2024_25)
df_2023_24_filtered = select_target_columns(df_2023_24)

df_2025_26 = df_2025_26[
    df_2025_26["No pupils (including dual registrations)"] > 49
]

# ============================================================
# Create Phase DataFrames
# ============================================================

phase_dfs = create_phase_dataframes(df_2025_26)

processed_phase_dfs = {}


# ============================================================
# Process Phases Through Functions
# ============================================================

for phase_name, phase_df in phase_dfs.items():

    print(f"\nProcessing {phase_name}")

    processed_df = phase_df.copy()

    processed_df = create_metric_totals(processed_df)

    processed_df = calculate_per_pupil_metrics(processed_df)
    processed_df = calculate_by_income_metrics(processed_df)
    processed_df = calculate_by_expenditure_metrics(processed_df)
    processed_df = calculate_percentiles(processed_df)

    processed_phase_dfs[phase_name] = processed_df


# ============================================================
# Join Historical Data
# ============================================================


hist_23 = df_2023_24_filtered.rename(
    columns=lambda c:
    f"{c}_2023-24"
    if c != "URN"
    else c
)

hist_24 = df_2024_25_filtered.rename(
    columns=lambda c:
    f"{c}_2024-25"
    if c != "URN"
    else c
)

for df in [hist_23, hist_24]:
    df["URN"] = (
        df["URN"]
        .astype(str)
        .str.strip()
        .str.split(".")
        .str[0]
    )

for phase_name, processed_df in processed_phase_dfs.items():

    processed_df["URN"] = (
        processed_df["URN"]
        .astype(str)
        .str.strip()
        .str.split(".")
        .str[0]
    )

    processed_df = processed_df.merge(
        hist_23,
        on="URN",
        how="left"
    )

    processed_df = processed_df.merge(
        hist_24,
        on="URN",
        how="left"
    )

    processed_phase_dfs[phase_name] = processed_df



# ============================================================
# Calculate Year-on-Year Changes
# ============================================================

patterns = {
    "No pupils": r"No pupils",
    "In-year Balance": r"In-year Balance",
    "Total Income": r"^Total Income:",
    "Total Expenditure": r"^(?!.*In-year).*Total Expenditure",
    "Revenue Reserve": r"Revenue Reserve"
}

for phase_name, processed_df in processed_phase_dfs.items():

    yoy_changes = {}

    for metric, pattern in patterns.items():

        current_col = find_col_by_pattern(
            pattern,
            processed_df
        )

        current = pd.to_numeric(
            processed_df[current_col],
            errors="coerce"
        )

        prev1 = pd.to_numeric(
            processed_df[f"{metric}_2024-25"],
            errors="coerce"
        )

        prev2 = pd.to_numeric(
            processed_df[f"{metric}_2023-24"],
            errors="coerce"
        )

        yoy_changes[
            f"{metric} Change (2025-26 vs 2024-25)"
        ] = (current - prev1)/prev1.replace(0, pd.NA)

        yoy_changes[
            f"{metric} Change (2024-25 vs 2023-24)"
        ] = (prev1 - prev2)/prev2.replace(0, pd.NA)

    processed_df = pd.concat(
        [
            processed_df,
            pd.DataFrame(
                yoy_changes,
                index=processed_df.index
            )
        ],
        axis=1
    )

    processed_phase_dfs[phase_name] = processed_df

# ============================================================
# Combine All Phases
# ============================================================

combined_df = pd.concat(
    processed_phase_dfs.values(),
    ignore_index=True
)

print(
    f"Combined dataframe contains "
    f"{combined_df.shape[0]:,} rows and "
    f"{combined_df.shape[1]:,} columns"
)

# ============================================================
# Export
# ============================================================

for phase_name, processed_df in processed_phase_dfs.items():

    safe_phase = (
        phase_name
        .replace("/", "_")
        .replace(" ", "_")
    )

    output_file = (
        f"CFR_2025-26_{safe_phase}_Processed.csv"
    )

    processed_df.to_csv(
        output_file,
        index=False
    )

    print(f"Exported: {output_file}")


# Combined export
combined_df.to_csv(
    "CFR_2025-26_All_Phases_Processed.csv",
    index=False
)

print("Exported: CFR_2025-26_All_Phases_Processed.csv")
