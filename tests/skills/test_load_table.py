import dq_checks
import drift_report
import eda_report
import eval_report
import pandas as pd
import pytest
import stat_test
from clean_profile import load_table as clean_profile_load_table
from compare_runs import load_table as compare_runs_load_table

# Each script carries its own copy of the loader so it runs standalone; this keeps them identical.
LOADERS = {
    "dq_checks": dq_checks.load_table,
    "drift_report": drift_report.load_table,
    "eda_report": eda_report.load_table,
    "eval_report": eval_report.load_table,
    "stat_test": stat_test.load_table,
    "clean_profile": clean_profile_load_table,
    "compare_runs": compare_runs_load_table,
}


@pytest.mark.parametrize("load", LOADERS.values(), ids=LOADERS.keys())
def test_loads_csv_and_parquet(load, tmp_path):
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    df.to_csv(tmp_path / "t.csv", index=False)
    df.to_parquet(tmp_path / "t.parquet")
    pd.testing.assert_frame_equal(load(str(tmp_path / "t.csv")), df)
    pd.testing.assert_frame_equal(load(str(tmp_path / "t.parquet")), df)


@pytest.mark.parametrize("load", LOADERS.values(), ids=LOADERS.keys())
def test_unsupported_extension_raises(load, tmp_path):
    (tmp_path / "t.xlsx").write_text("x")
    with pytest.raises(ValueError, match="Unsupported file type '.xlsx'"):
        load(str(tmp_path / "t.xlsx"))


@pytest.mark.parametrize("load", LOADERS.values(), ids=LOADERS.keys())
def test_missing_file_raises(load, tmp_path):
    with pytest.raises(FileNotFoundError):
        load(str(tmp_path / "nope.csv"))
