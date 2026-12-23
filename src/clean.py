"""Clean the raw Spanish university employee survey dataset.

Reads data/survey.csv (semicolon-delimited with European comma decimals),
keeps only the 15 most important columns with plain English names,
fixes data types, removes duplicates and unusable missing rows,
and saves data/cleaned_survey.csv.
"""

from pathlib import Path
import pandas as pd

# Default file paths relative to the project root
RAW_DATA_PATH = Path("data/survey.csv")
CLEAN_DATA_PATH = Path("data/cleaned_survey.csv")

# Map the 15 most important raw Spanish column names to plain English names
SELECTED_COLUMNS = {
    "ID": "employee_id",
    "Sexo": "sex",
    "Edad": "age",
    "Puesto": "job_type",
    "Contrato_rec": "contract_status",
    "Antigüedad_rec": "seniority_group",
    "Tecnoestrés": "technostress_score",
    "PSS_Total": "perceived_stress_score",
    "MBI_GS_Agotamiento": "burnout_exhaustion",
    "MBI_GS_Cinismo": "burnout_cynicism",
    "MBI_GS_Total_corregida": "burnout_high_flag",
    "GHQ_Total": "distress_score",
    "AWLS_sobrecarga": "workload_fit_score",
    "CDRISC_total": "resilience_score",
    "SL_total": "job_satisfaction_score",
}

# Columns that must contain numbers
NUMERIC_COLUMNS = [
    "employee_id",
    "age",
    "technostress_score",
    "perceived_stress_score",
    "burnout_exhaustion",
    "burnout_cynicism",
    "burnout_high_flag",
    "distress_score",
    "workload_fit_score",
    "resilience_score",
    "job_satisfaction_score",
]

# VERIFIED labels (checked against exact group counts/percentages in Asensio-Martinez et al., 2026)
SEX_LABELS = {1: "Female", 2: "Male"}
JOB_TYPE_LABELS = {1: "Academic & Research", 2: "Administrative & Service"}
CONTRACT_LABELS = {1: "Permanent", 2: "Temporary / Other"}
# Paper reports 60.3% (276/458) have 12+ years of seniority; exact sub-cuts for raw codes 1-4 are unverified
SENIORITY_LABELS = {1: "Under 12 years", 2: "12+ years"}


def load_raw_data(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw survey CSV using semicolon separator and comma decimals."""
    # utf-8-sig removes any invisible BOM character at the start of the file
    return pd.read_csv(path, sep=";", decimal=",", encoding="utf-8-sig")


def select_and_rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only the 15 important columns and rename them to plain English."""
    missing = [col for col in SELECTED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns in raw data: {missing}")

    # Copy so we never accidentally mutate the caller's DataFrame
    return df[list(SELECTED_COLUMNS.keys())].rename(columns=SELECTED_COLUMNS).copy()


def convert_numeric_types(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Convert numeric columns cleanly (handles European comma decimals like '2,75')."""
    result = df.copy()
    coerced_to_na = 0

    for col in NUMERIC_COLUMNS:
        if col not in result.columns:
            continue
        series = result[col]
        # Replace commas with dots if the column was read as text
        if series.dtype == "object" or pd.api.types.is_string_dtype(series):
            cleaned_text = series.astype("string").str.strip().str.replace(",", ".", regex=False)
            cleaned_text = cleaned_text.replace("", pd.NA)
            non_blank_before = cleaned_text.notna().sum()
            converted = pd.to_numeric(cleaned_text, errors="coerce")
            coerced_to_na += int(non_blank_before - converted.notna().sum())
            result[col] = converted
        else:
            non_blank_before = series.notna().sum()
            converted = pd.to_numeric(series, errors="coerce")
            coerced_to_na += int(non_blank_before - converted.notna().sum())
            result[col] = converted

    return result, coerced_to_na


def map_group_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Turn numeric group codes (1, 2) into readable text labels."""
    result = df.copy()
    # Keep unknown codes as "Unknown" instead of silently hiding them
    label_maps = {
        "sex": SEX_LABELS,
        "job_type": JOB_TYPE_LABELS,
        "contract_status": CONTRACT_LABELS,
        "seniority_group": SENIORITY_LABELS,
    }
    for col, mapping in label_maps.items():
        if col in result.columns:
            codes = pd.to_numeric(result[col], errors="coerce")
            result[col] = codes.map(mapping).fillna("Unknown")
    return result


def drop_duplicates_and_missing(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Remove duplicate rows/IDs and drop rows with missing core values."""
    rows_before = len(df)
    missing_cells_before = int(df.isna().sum().sum())

    # 1. Remove exact duplicate rows
    deduped = df.drop_duplicates()
    exact_dupes = rows_before - len(deduped)

    # 2. Remove duplicate employee IDs, keeping the first occurrence
    if "employee_id" in deduped.columns:
        before_id_dedup = len(deduped)
        deduped = deduped.drop_duplicates(subset=["employee_id"], keep="first")
        id_dupes = before_id_dedup - len(deduped)
    else:
        id_dupes = 0

    # 3. Drop rows missing any of the 15 required columns
    before_missing = len(deduped)
    cleaned = deduped.dropna().reset_index(drop=True)
    missing_rows_dropped = before_missing - len(cleaned)

    # Convert whole-number columns to tidy integer types after dropping NaNs
    for int_col in ["employee_id", "age", "burnout_high_flag"]:
        if int_col in cleaned.columns:
            cleaned[int_col] = cleaned[int_col].astype(int)

    stats = {
        "rows_before": rows_before,
        "exact_duplicates_removed": exact_dupes,
        "duplicate_ids_removed": id_dupes,
        "duplicates_removed": exact_dupes + id_dupes,
        "missing_cells_before": missing_cells_before,
        "missing_rows_dropped": missing_rows_dropped,
        "rows_after": len(cleaned),
        "missing_cells_after": int(cleaned.isna().sum().sum()),
    }
    return cleaned, stats


def clean_survey_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Run all cleaning steps in order and return (cleaned_df, summary)."""
    cols_before = df.shape[1]

    selected = select_and_rename_columns(df)
    numeric_df, coerced_to_na = convert_numeric_types(selected)
    labeled_df = map_group_labels(numeric_df)
    cleaned_df, stats = drop_duplicates_and_missing(labeled_df)

    # Add column and coercion counts to the summary report
    stats["columns_before"] = cols_before
    stats["columns_after"] = cleaned_df.shape[1]
    stats["invalid_numeric_coerced_to_na"] = coerced_to_na

    return cleaned_df, stats


def print_cleaning_summary(summary: dict) -> None:
    """Print a plain-English summary of what changed during cleaning."""
    print("=== Data Cleaning Summary ===")
    print(f"Rows before:                 {summary['rows_before']}")
    print(f"Columns before -> after:     {summary['columns_before']} -> {summary['columns_after']}")
    print(f"Exact duplicates removed:    {summary['exact_duplicates_removed']}")
    print(f"Duplicate IDs removed:       {summary['duplicate_ids_removed']}")
    print(f"Invalid numbers turned NA:   {summary['invalid_numeric_coerced_to_na']}")
    print(f"Missing cells before:        {summary['missing_cells_before']}")
    print(f"Rows dropped (missing data): {summary['missing_rows_dropped']}")
    print(f"Rows after:                  {summary['rows_after']}")
    print(f"Missing cells after:         {summary['missing_cells_after']}")
    print("=============================")


def run_cleaning(
    raw_path: Path = RAW_DATA_PATH,
    clean_path: Path = CLEAN_DATA_PATH,
) -> tuple[pd.DataFrame, dict]:
    """Load raw CSV, clean it, save cleaned CSV, and print summary."""
    raw_df = load_raw_data(raw_path)
    cleaned_df, summary = clean_survey_data(raw_df)

    clean_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(clean_path, index=False)
    print_cleaning_summary(summary)
    print(f"Saved cleaned dataset to: {clean_path}")
    return cleaned_df, summary


if __name__ == "__main__":
    run_cleaning()
