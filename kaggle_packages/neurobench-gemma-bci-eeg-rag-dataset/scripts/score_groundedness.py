#!/usr/bin/env python3
"""Score whether model outputs stay grounded to retrieved JapanEEG evidence."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
METRIC_RE = re.compile(r"\b(?:0\.\d+|\d+(?:\.\d+)?%)\b")


CANONICAL_METRICS = {
    "20%",
    "0.20",
    "21.2%",
    "0.212",
    "40.7%",
    "0.407",
    "52.1%",
    "0.521",
    "91.1%",
    "94.6%",
    "94.9%",
    "13.6",
    "16.1",
    "27.7",
    "49.2",
    "113",
    "128",
    "63",
    "62",
    "64",
    "5",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def normalize_metric(metric: str) -> str:
    return metric.strip()


def flatten_text(value: Any) -> str:
    if isinstance(value, dict):
        return " ".join(flatten_text(v) for v in value.values())
    if isinstance(value, list):
        return " ".join(flatten_text(v) for v in value)
    return str(value)


def load_tasks() -> dict[str, dict[str, Any]]:
    tasks = {}
    for path in sorted((ROOT / "tasks").glob("*.jsonl")):
        for row in load_jsonl(path):
            tasks[row["id"]] = row
    return tasks


def score_row(task: dict[str, Any], output: dict[str, Any]) -> dict[str, Any]:
    required = set(task.get("required_context_ids", []))
    citations = set(output.get("citations", []))
    citation_score = len(required & citations) / len(required) if required else 1.0

    text = flatten_text(output)
    used_metrics = {normalize_metric(metric) for metric in METRIC_RE.findall(text)}
    hallucinated = sorted(metric for metric in used_metrics if metric not in CANONICAL_METRICS)
    metric_score = 1.0 if not hallucinated else max(0.0, 1.0 - 0.25 * len(hallucinated))

    total = round(0.65 * citation_score + 0.35 * metric_score, 4)
    return {
        "citation_score": round(citation_score, 4),
        "metric_score": round(metric_score, 4),
        "groundedness_total": total,
        "hallucinated_metrics": hallucinated,
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/score_groundedness.py <model_outputs.jsonl>")

    tasks = load_tasks()
    rows = load_jsonl(Path(sys.argv[1]))
    scored = []
    for row in rows:
        scored.append({"model_id": row["model_id"], "task_id": row["task_id"], **score_row(tasks[row["task_id"]], row["output"])})

    by_model: dict[str, list[dict[str, Any]]] = {}
    for row in scored:
        by_model.setdefault(row["model_id"], []).append(row)

    summary = {}
    for model_id, model_rows in sorted(by_model.items()):
        summary[model_id] = {
            "groundedness_total": round(sum(row["groundedness_total"] for row in model_rows) / len(model_rows), 4),
            "citation_score": round(sum(row["citation_score"] for row in model_rows) / len(model_rows), 4),
            "metric_score": round(sum(row["metric_score"] for row in model_rows) / len(model_rows), 4),
            "hallucinated_metrics": sorted({m for row in model_rows for m in row["hallucinated_metrics"]}),
        }

    out_path = ROOT / "scoring" / "groundedness_report.json"
    out_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"Wrote {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
