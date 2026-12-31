import os
import tempfile
from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "russia-investigation.csv"
_WRITABLE_DATA_DIR = Path(tempfile.gettempdir()) / "russia_investigation_data" if os.environ.get("VERCEL") else BASE_DIR / "data"
CLEANED_FILE = _WRITABLE_DATA_DIR / "russia-investigation-cleaned.csv"
REPORT_FILE = _WRITABLE_DATA_DIR / "cleaning_report.txt"

NAME_COL = "name"
TYPE_COL = "type"
PRESIDENT_COL = "president"
INVESTIGATION_COL = "investigation"
INV_DAYS_COL = "investigation_days"
IND_DAYS_COL = "indictment_days"
CP_DAYS_COL = "cp_days"


def add_engineered_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Era grouping based on president
    era_map = {
        "Richard Nixon": "1970s",
        "Jimmy Carter": "1970s",
        "Ronald Reagan": "1980s",
        "George H.W. Bush": "1990s",
        "Bill Clinton": "1990s",
        "George W. Bush": "2000s",
        "Donald Trump": "2010s",
    }
    df["era"] = df[PRESIDENT_COL].map(era_map).fillna("Unknown")

    # Investigation duration group
    if INV_DAYS_COL in df.columns:
        try:
            df["duration_group"] = pd.qcut(
                df[INV_DAYS_COL],
                q=3,
                labels=["Short", "Medium", "Long"],
                duplicates="drop",
            ).astype(str)
        except Exception:
            df["duration_group"] = "Unknown"

    # Sequence for line/area charts
    df["sequence"] = np.arange(1, len(df) + 1)

    return df


def load_and_clean_data(path: Path = DATA_FILE) -> Tuple[pd.DataFrame, pd.DataFrame, str]:
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at {path}. Keep exact file name: data/russia-investigation.csv"
        )

    raw_df = pd.read_csv(path)
    df = raw_df.copy()

    rows_before, cols_before = df.shape
    missing_before = int(df.isna().sum().sum())
    duplicates_before = int(df.duplicated().sum())

    # Standardize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    # Clean text columns
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan, "<NA>": np.nan})

    # Remove duplicates
    df = df.drop_duplicates()

    # Parse date columns
    for col in ["investigation_start", "investigation_end", "cp_date"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Convert numeric columns
    for col in ["investigation_days", "indictment_days", "cp_days"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fix boolean columns
    for col in ["overturned", "pardoned", "american"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.lower().map(
                {"true": True, "false": False, "1": True, "0": False}
            )

    # Fill missing numeric values with median
    numeric_cols = df.select_dtypes(include=["number"]).columns
    for col in numeric_cols:
        median_val = df[col].median()
        df[col] = df[col].fillna(median_val)
        # Replace negative days where it doesn't make physical sense (investigation_days)
        if col == "investigation_days":
            df[col] = df[col].apply(lambda x: abs(x) if pd.notna(x) else x)

    # Fill missing text with mode or Unknown
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        if df[col].isna().sum() > 0:
            mode_val = df[col].mode(dropna=True)
            fill = mode_val.iloc[0] if not mode_val.empty else "Unknown"
            df[col] = df[col].fillna(fill)

    # Fill missing boolean with False
    for col in ["overturned", "pardoned", "american"]:
        if col in df.columns:
            df[col] = df[col].fillna(False)

    df = add_engineered_features(df)

    rows_after, cols_after = df.shape
    missing_after = int(df.isna().sum().sum())
    duplicates_after = int(df.duplicated().sum())

    CLEANED_FILE.parent.mkdir(exist_ok=True)
    df.to_csv(CLEANED_FILE, index=False)

    report = f"""
DATA CLEANING REPORT
====================
Dataset file used exactly as required: data/russia-investigation.csv

Rows before cleaning: {rows_before}
Rows after cleaning: {rows_after}

Columns before cleaning: {cols_before}
Columns after cleaning: {cols_after}

Missing values before cleaning: {missing_before}
Missing values after cleaning: {missing_after}

Duplicate rows before cleaning: {duplicates_before}
Duplicate rows after cleaning: {duplicates_after}

Cleaning and preprocessing steps:
1. Loaded the raw, uncleaned CSV dataset from data/russia-investigation.csv.
2. Standardized column names (lowercase, underscores).
3. Cleaned text values (stripped whitespace, replaced nan strings with NaN).
4. Removed duplicate rows.
5. Parsed date columns: investigation_start, investigation_end, cp_date.
6. Converted numeric columns: investigation_days, indictment_days, cp_days.
7. Standardized boolean columns: overturned, pardoned, american.
8. Filled missing numeric values with the median.
9. Filled missing text values with the mode.
10. Filled missing boolean values with False.
11. Added engineered features: era, duration_group, sequence.
12. Saved cleaned data as data/russia-investigation-cleaned.csv.
""".strip()

    REPORT_FILE.write_text(report, encoding="utf-8")

    return raw_df, df, report


def apply_filters(
    df: pd.DataFrame,
    selected_investigations: List[str],
    selected_presidents: List[str],
    selected_types: List[str],
    selected_eras: List[str],
    min_inv_days: float,
    max_inv_days: float,
    american_only: bool,
    search_text: str,
) -> pd.DataFrame:
    filtered = df.copy()

    if selected_investigations:
        filtered = filtered[filtered[INVESTIGATION_COL].isin(selected_investigations)]

    if selected_presidents:
        filtered = filtered[filtered[PRESIDENT_COL].isin(selected_presidents)]

    if selected_types:
        filtered = filtered[filtered[TYPE_COL].isin(selected_types)]

    if selected_eras and "era" in filtered.columns:
        filtered = filtered[filtered["era"].isin(selected_eras)]

    filtered = filtered[
        (filtered[INV_DAYS_COL] >= min_inv_days)
        & (filtered[INV_DAYS_COL] <= max_inv_days)
    ]

    if american_only:
        filtered = filtered[filtered["american"] == True]

    if search_text and search_text.strip():
        query = search_text.strip().lower()
        filtered = filtered[
            filtered.astype(str).apply(
                lambda row: row.str.lower().str.contains(query, na=False).any(),
                axis=1,
            )
        ]

    return filtered.reset_index(drop=True)


def get_summary(filtered: pd.DataFrame) -> dict:
    if filtered.empty:
        return {
            "total_records": 0,
            "total_people": 0,
            "total_investigations": 0,
            "avg_inv_days": 0,
            "total_pardoned": 0,
            "total_overturned": 0,
        }

    return {
        "total_records": int(len(filtered)),
        "total_people": int(filtered[NAME_COL].nunique()),
        "total_investigations": int(filtered[INVESTIGATION_COL].nunique()),
        "avg_inv_days": round(float(filtered[INV_DAYS_COL].mean()), 1),
        "total_pardoned": int(filtered["pardoned"].sum()) if "pardoned" in filtered.columns else 0,
        "total_overturned": int(filtered["overturned"].sum()) if "overturned" in filtered.columns else 0,
    }


def save_filtered_csv(filtered: pd.DataFrame) -> str:
    output = _WRITABLE_DATA_DIR / "filtered_dashboard_data.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    filtered.to_csv(output, index=False)
    return str(output)
