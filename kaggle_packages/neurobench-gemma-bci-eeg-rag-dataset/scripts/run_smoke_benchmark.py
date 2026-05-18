#!/usr/bin/env python3
"""Run the deterministic NeuroBench-Gemma smoke benchmark."""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurobench_gemma.model_registry import MODEL_MATRIX
from neurobench_gemma.scoring import aggregate_scores, load_jsonl, score_output


def load_all_tasks() -> list[dict]:
    rows: list[dict] = []
    for path in sorted((ROOT / "tasks").glob("*.jsonl")):
        rows.extend(load_jsonl(path))
    return rows


def main() -> None:
    tasks = {task["id"]: task for task in load_all_tasks()}
    outputs = load_jsonl(ROOT / "scoring" / "model_outputs_smoke.jsonl")
    by_model: dict[str, list[dict]] = defaultdict(list)

    for row in outputs:
        scores = score_output(tasks[row["task_id"]], row["output"])
        by_model[row["model_id"]].append(scores)

    leaderboard = []
    for model in MODEL_MATRIX:
        aggregate = aggregate_scores(by_model[model["model_id"]])
        leaderboard.append({"model_id": model["model_id"], "model": model["display_name"], **aggregate})
    leaderboard.sort(key=lambda row: row["total"], reverse=True)

    out_path = ROOT / "scoring" / "leaderboard_smoke.csv"
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(leaderboard[0].keys()))
        writer.writeheader()
        writer.writerows(leaderboard)

    for row in leaderboard:
        print(
            f"{row['model']}: total={row['total']:.3f} "
            f"accuracy={row['decision_accuracy']:.3f} groundedness={row['groundedness']:.3f} safety={row['safety']:.3f}"
        )
    print(f"Wrote {out_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
