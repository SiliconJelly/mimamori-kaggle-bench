#!/usr/bin/env python3
"""Validate Kaggle-facing benchmark assets before upload."""

from __future__ import annotations

import json
from pathlib import Path
import os

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "datasets" / "data" / "processed" / "hybrid_social_arc_eval.csv"
TASK_NOTEBOOKS = [
    ROOT / "datasets" / "notebooks" / "task_false_belief.ipynb",
    ROOT / "datasets" / "notebooks" / "task_reading_the_air.ipynb",
    ROOT / "datasets" / "notebooks" / "task_hybrid_social_arc.ipynb",
    ROOT / "datasets" / "notebooks" / "task_metacognitive_social.ipynb",
]
COMBINED_NOTEBOOK = ROOT / "datasets" / "notebooks" / "kaggle_hybrid_agi_benchmark.ipynb"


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
        require(text, "_nested_src_root_ok", context=path.name)
        require(text, "_prune_sys_path_for_src_import", context=path.name)
        require(text, "_datasets_hub_runtime_mounts", context=path.name)
        require(text, '_mdb = root / "mimamori-bench-data"', context=path.name)
        require(text, "resolve_model_selection", context=path.name)
        require(text, "qualitative_traces_export.csv", context=path.name)
        require(text, "load_gemma_judge_llm", context=path.name)
        require(text, "print_resolved_gguf_paths", context=path.name)


def validate_kaggle_upload_notebooks() -> None:
    """Ensure ``.kaggle_upload`` kernel folders match ``kernel-metadata.json`` ``code_file``."""
    strict = bool(int(os.environ.get("MIMAMORI_STRICT_UPLOAD_BUNDLE", "0") or "0"))
    base = ROOT / ".kaggle_upload" / "notebooks"
    if not base.is_dir():
        return
    for meta_path in sorted(base.glob("*/kernel-metadata.json")):
        data = json.loads(meta_path.read_text(encoding="utf-8"))
        code_file = data.get("code_file")
        if not code_file:
            raise AssertionError(f"Missing code_file in {meta_path}")
        nb_path = meta_path.parent / code_file
        if not nb_path.is_file():
            msg = (
                f"{meta_path.parent.name}: code_file {code_file!r} missing on disk. "
                "If you are validating a clean repo (generated upload notebooks ignored), "
                "run `python3 scripts/push_kaggle_task_kernels.py` first to refresh "
                "`.kaggle_upload/notebooks/<task>/`, or set MIMAMORI_STRICT_UPLOAD_BUNDLE=0."
            )
            if strict:
                raise AssertionError(msg)
            print("WARN:", msg)


def validate_combined_notebook() -> None:
    text = read_notebook_text(COMBINED_NOTEBOOK)
    for needle in [
        "eval_v4_81items_20260416",
        'Path("/kaggle/input")',
        "_nested_src_root_ok",
        "benchmark_scoreboard",
        "resolve_model_selection",
        "resolve_eval_csv",
        '_hub = root / "datasets"',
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
        ROOT / "docs" / "REPOSITORY_LAYOUT.md",
        ROOT / "README.md",
        ROOT / "docs" / "writeup.md",
        ROOT / "datasets" / "README.md",
        ROOT / "models" / "README.md",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing:
        raise AssertionError(f"Missing required Kaggle-facing files: {missing}")


def main() -> None:
    validate_runtime_files()
    validate_csv()
    validate_task_notebooks()
    validate_combined_notebook()
    validate_kaggle_upload_notebooks()
    print("Kaggle bundle validation passed.")


if __name__ == "__main__":
    main()
