from parse_metrics import (
    build_summary,
    find_artifact_mentions,
    find_key_value_metrics,
    find_tracking_urls,
)


def test_find_key_value_metrics_equals_form():
    metrics = find_key_value_metrics("train_loss=0.342 val_accuracy=0.91")
    assert metrics == {"train_loss": 0.342, "val_accuracy": 0.91}


def test_find_key_value_metrics_colon_form():
    metrics = find_key_value_metrics("epoch 3: loss: 0.12")
    assert metrics["loss"] == 0.12


def test_find_key_value_metrics_ignores_non_metric_kv():
    metrics = find_key_value_metrics("batch_size=32")
    assert metrics == {}


def test_find_tracking_urls_mlflow():
    urls = find_tracking_urls("View run at: https://mlflow.example.com/runs/abc123")
    assert urls["mlflow"] == "https://mlflow.example.com/runs/abc123"
    assert urls["wandb"] is None


def test_find_tracking_urls_none_found():
    urls = find_tracking_urls("no tracking here")
    assert urls == {"mlflow": None, "wandb": None}


def test_find_artifact_mentions():
    text = "Saved checkpoint to models/best.ckpt\nother line"
    mentions = find_artifact_mentions(text)
    assert len(mentions) == 1
    assert "best.ckpt" in mentions[0]


def test_build_summary_full():
    text = "train_loss=0.5\nSaved to model.pkl\nhttps://wandb.ai/team/proj/runs/xyz"
    summary = build_summary(text)
    assert "train_loss: 0.5" in summary
    assert "wandb.ai" in summary
    assert "model.pkl" in summary
