#!/usr/bin/env python3
"""Score a JSONL file of model outputs against NeuroBench-Gemma tasks."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurobench_gemma.scoring import aggregate_scores, load_jsonl, score_output


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 scripts/score_neurobench.py <model_outputs.jsonl>")
    tasks = {}
    for path in sorted((ROOT / "tasks").glob("*.jsonl")):
        for row in load_jsonl(path):
            tasks[row["id"]] = row
    rows = []
    for row in load_jsonl(Path(sys.argv[1])):
        rows.append(score_output(tasks[row["task_id"]], row["output"]))
    print(json.dumps(aggregate_scores(rows), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
