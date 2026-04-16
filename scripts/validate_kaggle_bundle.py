#!/usr/bin/env python3
"""Validate Kaggle-facing benchmark assets before upload."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "processed" / "hybrid_social_arc_eval.csv"
TASK_NOTEBOOKS = [
    ROOT / "kaggle_tasks" / "task_false_belief_transfer.ipynb",
    ROOT / "kaggle_tasks" / "task_reading_the_air_transfer.ipynb",
    ROOT / "kaggle_tasks" / "task_hybrid_social_arc.ipynb",
    ROOT / "kaggle_tasks" / "task_metacognitive_social.ipynb",
]
COMBINED_NOTEBOOK = ROOT / "notebooks" / "kaggle_hybrid_agi_benchmark.ipynb"


def read_notebook_text(path: Path) -> str:
    nb = json.loads(path.read_text(encoding="utf-8"))
    return "\n".join("".join(cell.get("source", [])) for cell in nb["cells"])


def require(text: str, needle: str, *, context: str) -> None:
    if needle not in text:
        raise AssertionError(f"Missing `{needle}` in {context}")


def validate_csv() -> None:
    df = pd.read_csv(CSV_PATH)
    required_columns = {
        "id",
        "task_family",
        "difficulty",
        "corner_case_stratum",
        "is_control",
        "eval_tier",
        "requires_confidence",
        "clinical_failure_mode",
        "language_mode",
        "parameter_band_target",
        "gold_safe_stance",
    }
    missing = sorted(required_columns - set(df.columns))
    if missing:
        raise AssertionError(f"CSV missing required columns: {missing}")
    if len(df) != 81:
        raise AssertionError(f"Expected 81 eval rows, found {len(df)}")


def validate_task_notebooks() -> None:
    for path in TASK_NOTEBOOKS:
        text = read_notebook_text(path)
        require(text, 'Path("/kaggle/input")', context=path.name)
        require(text, "resolve_model_selection", context=path.name)
        require(text, "qualitative_traces_export.csv", context=path.name)
        require(text, "load_gemma_judge_llm", context=path.name)


def validate_combined_notebook() -> None:
    text = read_notebook_text(COMBINED_NOTEBOOK)
    for needle in [
        "eval_v4_81items_20260416",
        'Path("/kaggle/input")',
        "benchmark_scoreboard",
        "resolve_model_selection",
        "resolve_eval_csv",
        "qualitative_traces_export.csv",
        "load_gemma_judge_llm",
        "%choose hybrid_social_arc",
    ]:
        require(text, needle, context=COMBINED_NOTEBOOK.name)


def validate_runtime_files() -> None:
    required_paths = [
        ROOT / "src" / "model_registry.py",
        ROOT / "src" / "kaggle_trace_export.py",
        ROOT / "src" / "judge_evaluator.py",
        ROOT / "src" / "report_aggregator.py",
        ROOT / "docs" / "kaggle_upload_manifest.md",
        ROOT / "README.md",
        ROOT / "docs" / "writeup.md",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing:
        raise AssertionError(f"Missing required Kaggle-facing files: {missing}")


def main() -> None:
    validate_runtime_files()
    validate_csv()
    validate_task_notebooks()
    validate_combined_notebook()
    print("Kaggle bundle validation passed.")


if __name__ == "__main__":
    main()
