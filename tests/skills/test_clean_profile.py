import pandas as pd
from clean_profile import (
    find_numeric_looking_objects,
    find_outlier_candidates,
    suggest_null_strategy,
)


def test_suggest_null_strategy_no_nulls():
    assert suggest_null_strategy("a", 0.0, "int64") == "no nulls"


def test_suggest_null_strategy_high_null_suggests_drop():
    assert "dropping the column" in suggest_null_strategy("a", 0.7, "float64")


def test_suggest_null_strategy_numeric_suggests_median():
    assert "median" in suggest_null_strategy("a", 0.2, "float64")


def test_suggest_null_strategy_categorical_suggests_mode():
    assert "mode" in suggest_null_strategy("a", 0.2, "object")


def test_find_outlier_candidates():
    df = pd.DataFrame({"a": [1, 2, 3, 4, 5, 100]})
    outliers = find_outlier_candidates(df, ["a"])
    assert outliers == {"a": 1}


def test_find_outlier_candidates_none_when_constant():
    df = pd.DataFrame({"a": [5, 5, 5, 5]})
    assert find_outlier_candidates(df, ["a"]) == {}


def test_find_numeric_looking_objects():
    df = pd.DataFrame({"a": ["1", "2", "3"], "b": ["x", "y", "z"]})
    assert find_numeric_looking_objects(df) == ["a"]
