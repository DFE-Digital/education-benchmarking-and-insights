from pathlib import Path

import pandas as pd


REQUIRED_RECOMMENDATION_COLUMNS = {
    "id",
    "text",
}


def load_recommendations(file_path: str) -> pd.DataFrame:
    """
    Load recommendations from CSV or Excel.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    suffix = path.suffix.lower()

    if suffix == ".csv":
        df = pd.read_csv(path)

    elif suffix in [".xlsx", ".xls"]:
        df = pd.read_excel(
            path,
            engine="openpyxl"
        )

    else:
        raise ValueError(
            f"Unsupported file type: {suffix}"
        )

    if df.empty:
        raise ValueError(
            f"File contains no records: {file_path}"
        )

    missing_columns = (
        REQUIRED_RECOMMENDATION_COLUMNS
        - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            f"{sorted(missing_columns)}"
        )

    return df


def load_metric_document(file_path: str) -> str:
    """
    Load metric documentation from a text file.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    content = path.read_text(
        encoding="utf-8"
    ).strip()

    if not content:
        raise ValueError(
            f"Metric file is empty: {file_path}"
        )

    return content
