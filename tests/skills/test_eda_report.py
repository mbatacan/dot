import pandas as pd
from eda_report import build_report


def test_build_report_basic(tmp_path):
    path = tmp_path / "data.csv"
    pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "x"]}).to_csv(path, index=False)

    report = build_report(str(path), target=None)

    assert "3 rows" in report
    assert "2 columns" in report
    assert "### Flags" in report


def test_build_report_flags_constant_column(tmp_path):
    path = tmp_path / "data.csv"
    pd.DataFrame({"a": [1, 1, 1], "b": [1, 2, 3]}).to_csv(path, index=False)

    report = build_report(str(path), target=None)

    assert "Constant column: a" in report


def test_build_report_with_target(tmp_path):
    path = tmp_path / "data.csv"
    df = pd.DataFrame({"a": range(20), "target": range(20)})
    df.to_csv(path, index=False)

    report = build_report(str(path), target="target")

    assert "### Target: target" in report
    assert "Possible leakage: a" in report


def test_build_report_missing_target_column(tmp_path):
    path = tmp_path / "data.csv"
    pd.DataFrame({"a": [1, 2]}).to_csv(path, index=False)

    report = build_report(str(path), target="nope")

    assert "not found in data" in report
