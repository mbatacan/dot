import pandas as pd
import pytest
from compare_runs import diff_params, flag_suspicious, rank_runs


def make_runs() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "run_id": ["a", "b", "c", "d"],
            "status": ["FINISHED", "FINISHED", "FINISHED", "FAILED"],
            "metrics.val_auc": [0.80, 0.85, 0.995, 0.70],
            "metrics.train_auc": [0.82, 0.99, 0.999, 0.71],
            "params.lr": ["0.1", "0.01", "0.01", "0.1"],
            "params.max_depth": ["3", "6", "6", "3"],
            "params.seed": ["42", "42", None, "42"],
        }
    )


def test_rank_runs_max_orders_best_first():
    ranked = rank_runs(make_runs(), "val_auc", "max", top=2)
    assert list(ranked["run_id"]) == ["c", "b"]


def test_rank_runs_min_orders_lowest_first():
    ranked = rank_runs(make_runs(), "val_auc", "min", top=1)
    assert list(ranked["run_id"]) == ["d"]


def test_rank_runs_unknown_metric_raises():
    with pytest.raises(KeyError, match="metrics.nope"):
        rank_runs(make_runs(), "nope", "max", top=3)


def test_diff_params_only_returns_varying_params():
    diff = diff_params(make_runs().iloc[:3])
    assert set(diff.columns) == {"params.lr", "params.max_depth", "params.seed"}
    assert "params.nothing" not in diff.columns


def test_flag_suspicious_reports_each_reason():
    flags = flag_suspicious(make_runs(), "val_auc", train_metric="train_auc")
    reasons = {run_id: " ".join(r) for run_id, r in flags.items()}
    assert "too good" in reasons["c"]
    assert "no seed" in reasons["c"]
    assert "gap" in reasons["b"]
    assert "FAILED" in reasons["d"]
    assert "a" not in reasons
