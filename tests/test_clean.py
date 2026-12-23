"""Unit tests for the data cleaning helpers in src/clean.py."""

import pandas as pd

from src.clean import (
    SELECTED_COLUMNS,
    clean_survey_data,
    convert_numeric_types,
    drop_duplicates_and_missing,
    select_and_rename_columns,
)


def _make_sample_raw_df() -> pd.DataFrame:
    """Build a tiny fake raw DataFrame matching the 15 required Spanish columns."""
    return pd.DataFrame(
        {
            "ID": [1, 2],
            "Sexo": [1, 2],
            "Edad": [35, 50],
            "Puesto": [1, 2],
            "Contrato_rec": [1, 2],
            "Antigüedad_rec": [1, 2],
            "Tecnoestrés": ["3", "5"],
            "PSS_Total": ["15", "24"],
            "MBI_GS_Agotamiento": ["1,5", "4,25"],
            "MBI_GS_Cinismo": ["1,25", "3,5"],
            "MBI_GS_Total_corregida": [0, 1],
            "GHQ_Total": [10, 19],
            "AWLS_sobrecarga": [11, 6],
            "CDRISC_total": [32, 22],
            "SL_total": [80, 55],
            "Extra_Ignored_Column": ["ignore_me", "ignore_me_too"],
        }
    )


def test_select_and_rename_keeps_only_15_plain_english_columns():
    raw = _make_sample_raw_df()
    result = select_and_rename_columns(raw)

    assert list(result.columns) == list(SELECTED_COLUMNS.values())
    assert result.shape[1] == 15
    assert "Extra_Ignored_Column" not in result.columns


def test_convert_numeric_types_parses_comma_decimals_and_flags_bad_text():
    df = pd.DataFrame(
        {
            "burnout_exhaustion": ["2,75", "bad_text", "4.5", ""],
            "age": ["30", "45", "50", "60"],
        }
    )
    converted, coerced_count = convert_numeric_types(df)

    assert converted["burnout_exhaustion"].iloc[0] == 2.75
    assert pd.isna(converted["burnout_exhaustion"].iloc[1])
    assert converted["burnout_exhaustion"].iloc[2] == 4.5
    assert pd.isna(converted["burnout_exhaustion"].iloc[3])
    # Only "bad_text" was non-blank and failed conversion
    assert coerced_count == 1


def test_drop_duplicates_removes_exact_and_id_duplicates():
    df = pd.DataFrame(
        {
            "employee_id": [1, 1, 2, 2],
            "age": [30, 30, 40, 41],
            "burnout_high_flag": [0, 0, 1, 1],
        }
    )
    cleaned, summary = drop_duplicates_and_missing(df)

    assert len(cleaned) == 2
    assert summary["exact_duplicates_removed"] == 1
    assert summary["duplicate_ids_removed"] == 1
    assert summary["duplicates_removed"] == 2


def test_drop_duplicates_and_missing_drops_incomplete_rows():
    df = pd.DataFrame(
        {
            "employee_id": [1, 2, 3],
            "age": [30, None, 50],
            "perceived_stress_score": [12.0, 18.0, None],
            "burnout_high_flag": [0, 1, 0],
        }
    )
    cleaned, summary = drop_duplicates_and_missing(df)

    assert len(cleaned) == 1
    assert summary["missing_rows_dropped"] == 2
    assert summary["missing_cells_after"] == 0


def test_clean_survey_data_end_to_end_maps_readable_labels():
    raw = _make_sample_raw_df()
    cleaned, summary = clean_survey_data(raw)

    assert cleaned.shape == (2, 15)
    assert list(cleaned["sex"]) == ["Female", "Male"]
    assert list(cleaned["job_type"]) == ["Academic & Research", "Administrative & Service"]
    assert list(cleaned["contract_status"]) == ["Permanent", "Temporary / Other"]
    assert cleaned["burnout_exhaustion"].tolist() == [1.5, 4.25]
    assert summary["rows_before"] == 2
    assert summary["rows_after"] == 2
