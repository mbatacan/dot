import pandas as pd
from dq_checks import (
    check_dtype_stability,
    check_key_uniqueness,
    check_nulls,
    check_row_count,
    check_schema_diff,
)


def test_check_row_count_pass():
    assert "PASS" in check_row_count(100, 105)


def test_check_row_count_fail():
    assert "FAIL" in check_row_count(50, 100)


def test_check_row_count_skip_without_expected():
    assert "SKIP" in check_row_count(50, None)


def test_check_key_uniqueness_pass():
    df = pd.DataFrame({"id": [1, 2, 3]})
    assert "PASS" in check_key_uniqueness(df, "id")


def test_check_key_uniqueness_fail_on_dupes():
    df = pd.DataFrame({"id": [1, 1, 2]})
    assert "FAIL" in check_key_uniqueness(df, "id")


def test_check_key_uniqueness_missing_column():
    df = pd.DataFrame({"id": [1, 2]})
    assert "FAIL" in check_key_uniqueness(df, "missing")


def test_check_nulls_flags_above_threshold():
    df = pd.DataFrame({"a": [1, None, None, None]})
    lines = check_nulls(df)
    assert any("FAIL" in line for line in lines)


def test_check_nulls_clean():
    df = pd.DataFrame({"a": [1, 2, 3]})
    assert "PASS" in check_nulls(df)[0]


def test_check_dtype_stability_flags_numeric_looking_object():
    df = pd.DataFrame({"a": ["1", "2", "3", "4"]})
    lines = check_dtype_stability(df)
    assert any("looks numeric" in line for line in lines)


def test_check_schema_diff_no_snapshot(tmp_path):
    df = pd.DataFrame({"a": [1]})
    lines = check_schema_diff(df, tmp_path / "missing.json")
    assert "No snapshot" in lines[0]


def test_check_schema_diff_detects_added_column(tmp_path):
    snapshot = tmp_path / "schema.json"
    snapshot.write_text('{"a": "int64"}')
    df = pd.DataFrame({"a": [1], "b": [2]})

    lines = check_schema_diff(df, snapshot)

    assert any("Added columns" in line and "b" in line for line in lines)
