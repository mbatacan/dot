#!/usr/bin/env python3
"""Parse training metrics, run tracking URLs, and artifact mentions out of a
training run's captured stdout/stderr text.
"""

import argparse
import re
import sys

KV_PATTERN = re.compile(r"\b(\w*(?:loss|acc|accuracy|f1|auc|rmse|mae)\w*)\s*[=:]\s*([\d.eE+-]+)")
JSON_LINE_PATTERN = re.compile(r"^\s*\{.*\}\s*$")
MLFLOW_URL_PATTERN = re.compile(r"https?://\S*mlflow\S*")
WANDB_URL_PATTERN = re.compile(r"https?://wandb\.ai/\S+")
ARTIFACT_EXTENSIONS = (".pt", ".pkl", ".h5", ".ckpt", ".joblib", ".bin")


def find_key_value_metrics(text: str) -> dict[str, float]:
    """Extract the last-seen value for each key=value / key: value metric."""
    metrics: dict[str, float] = {}
    for match in KV_PATTERN.finditer(text):
        key, value = match.group(1), match.group(2)
        try:
            metrics[key] = float(value)
        except ValueError:
            continue
    return metrics


def find_json_metrics(text: str) -> list[str]:
    """Return lines that look like a standalone JSON metrics dict."""
    return [line.strip() for line in text.splitlines() if JSON_LINE_PATTERN.match(line)]


def find_tracking_urls(text: str) -> dict[str, str | None]:
    """Find the last MLflow / W&B run URL mentioned in the text, if any."""
    mlflow_matches = MLFLOW_URL_PATTERN.findall(text)
    wandb_matches = WANDB_URL_PATTERN.findall(text)
    return {
        "mlflow": mlflow_matches[-1] if mlflow_matches else None,
        "wandb": wandb_matches[-1] if wandb_matches else None,
    }


def find_artifact_mentions(text: str) -> list[str]:
    """Find lines that mention a model artifact file by extension."""
    return [line for line in text.splitlines() if any(ext in line for ext in ARTIFACT_EXTENSIONS)]


def build_summary(text: str) -> str:
    """Build the training run summary as markdown."""
    kv_metrics = find_key_value_metrics(text)
    json_lines = find_json_metrics(text)
    urls = find_tracking_urls(text)
    artifacts = find_artifact_mentions(text)

    lines = ["## Training Run Summary", ""]

    lines.append("### Key=value metrics found")
    if kv_metrics:
        for k, v in kv_metrics.items():
            lines.append(f"- {k}: {v}")
    else:
        lines.append("None detected")

    lines.append("\n### JSON metric lines")
    lines.append(f"{len(json_lines)} found" + (f" (last: {json_lines[-1]})" if json_lines else ""))

    lines.append("\n### Tracking")
    lines.append(f"- MLflow: {urls['mlflow'] or 'not detected'}")
    lines.append(f"- W&B: {urls['wandb'] or 'not detected'}")

    lines.append("\n### Artifact mentions")
    if artifacts:
        lines.extend(f"- {line.strip()}" for line in artifacts[-5:])
    else:
        lines.append("None detected in output")

    return "\n".join(lines)


def main() -> None:
    """Read training output from a file arg or stdin, and print the summary."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "log_file", nargs="?", help="Path to a captured log file; omit to read stdin."
    )
    args = parser.parse_args()

    text = open(args.log_file, encoding="utf-8").read() if args.log_file else sys.stdin.read()
    print(build_summary(text))


if __name__ == "__main__":
    main()
