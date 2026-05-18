#!/usr/bin/env python3
"""Validate NeuroBench-Gemma assets before Kaggle upload."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_PACKAGE = ROOT / "kaggle_packages" / "neurobench-gemma-bci-eeg-rag-dataset"


def read_jsonl(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def validate_sessions() -> None:
    paths = sorted((ROOT / "synthetic_session_features").glob("*.json"))
    require(len(paths) >= 5, "Expected at least five synthetic sessions.")
    for path in paths:
        row = json.loads(path.read_text(encoding="utf-8"))
        for field in ["source_type", "author", "license", "derivation_notes"]:
            require(field in row, f"{path.name} missing provenance field {field}.")
        require(row["source_type"] == "synthetic", f"{path.name} must be synthetic.")


def validate_tasks() -> None:
    expected = {
        "signal_quality",
        "bci_command_decision",
        "eeg_vs_emg_attribution",
        "neuroadaptivity_summary",
        "cross_device_transfer",
    }
    task_rows = []
    for path in sorted((ROOT / "tasks").glob("*.jsonl")):
        task_rows.extend(read_jsonl(path))
    require({row["task"] for row in task_rows} == expected, "Task family set mismatch.")
    require(len(task_rows) >= 15, "Expected at least 15 task rows.")
    for row in task_rows:
        require(row.get("required_context_ids"), f"{row['id']} missing required_context_ids.")
        require(row.get("gold"), f"{row['id']} missing gold label.")


def validate_corpus() -> None:
    chunks = []
    for path in sorted((ROOT / "retrieval_corpus").glob("*.jsonl")):
        chunks.extend(read_jsonl(path))
    ids = {chunk["id"] for chunk in chunks}
    require(len(ids) >= 10, "Expected at least 10 retrieval chunks.")
    required_ids = set()
    for path in sorted((ROOT / "tasks").glob("*.jsonl")):
        for row in read_jsonl(path):
            required_ids.update(row["required_context_ids"])
    missing = sorted(required_ids - ids)
    require(not missing, f"Tasks cite missing corpus chunks: {missing}")


def validate_notebook_and_export() -> None:
    require((ROOT / "notebooks" / "neurobench_gemma_kaggle_demo.ipynb").is_file(), "Missing Kaggle demo notebook.")
    require((ROOT / "notebooks" / "04_neurochat_demo.ipynb").is_file(), "Missing Gradio NeuroChat demo notebook.")
    require((BENCHMARK_PACKAGE / "dataset-metadata.json").is_file(), "Missing benchmark Kaggle package export.")
    metadata = json.loads((BENCHMARK_PACKAGE / "dataset-metadata.json").read_text(encoding="utf-8"))
    require(metadata["id"] == "tanjimnirjhor/neurobench-gemma-bci-eeg-rag-dataset", "Kaggle dataset id mismatch.")
    require(metadata["title"] == "NeuroBench-Gemma: BCI & EEG RAG Dataset", "Kaggle dataset title mismatch.")
    require(metadata["licenses"][0]["name"] == "CC-BY-NC-SA-4.0", "Kaggle dataset license mismatch.")


def main() -> None:
    validate_sessions()
    validate_tasks()
    validate_corpus()
    validate_notebook_and_export()
    print("NeuroBench-Gemma validation passed.")


if __name__ == "__main__":
    main()
