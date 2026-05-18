#!/usr/bin/env python3
"""Validate uploadable Kaggle packages."""

from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ROOT / "kaggle_packages"
BAD_PARTS = {".git", ".datalad", ".venv", "__pycache__", ".DS_Store"}


def fail(message: str) -> None:
    raise AssertionError(message)


def validate_json_files(root: Path) -> None:
    for path in root.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))
    for path in root.rglob("*.ipynb"):
        json.loads(path.read_text(encoding="utf-8"))


def validate_jsonl_files(root: Path) -> None:
    for path in root.rglob("*.jsonl"):
        with path.open("r", encoding="utf-8") as handle:
            for lineno, line in enumerate(handle, start=1):
                if line.strip():
                    json.loads(line)


def validate_no_artifacts(root: Path) -> None:
    for path in root.rglob("*"):
        if any(part in BAD_PARTS for part in path.parts):
            fail(f"Non-uploadable artifact in package: {path}")
        if path.is_symlink() and not path.exists():
            fail(f"Broken symlink in package: {path}")


def validate_benchmark() -> None:
    pkg = PACKAGES / "neurobench-gemma-bci-eeg-rag-dataset"
    if not pkg.exists():
        fail("Missing benchmark package.")
    for rel in ["dataset-metadata.json", "README.md", "src/neurobench_gemma/rag.py", "notebooks/neurobench_gemma_kaggle_demo.ipynb"]:
        if not (pkg / rel).exists():
            fail(f"Benchmark package missing {rel}")
    text = (pkg / "notebooks" / "neurobench_gemma_kaggle_demo.ipynb").read_text(encoding="utf-8")
    if "/kaggle/input/neurobench-gemma-bci-eeg-rag-dataset" not in text:
        fail("Benchmark notebook missing Kaggle input import bootstrap.")


def validate_ds007591_if_present() -> None:
    pkg = PACKAGES / "japaneeg-ds007591-raw-eeg-emg-mini"
    if not pkg.exists():
        print("WARN: Dataset 01 package missing; raw EDF package not built yet.")
        return
    edfs = sorted((pkg / "raw" / "ds007591").rglob("*_eeg.edf"))
    if not edfs:
        fail("Dataset 01 package has no EDF file.")
    for edf in edfs:
        if edf.is_symlink() or not edf.exists() or edf.stat().st_size == 0:
            fail(f"Invalid EDF in Dataset 01 package: {edf}")
    for rel in ["provenance/checksums_sha256.csv", "provenance/source_urls.json", "docs/safety_and_license.md", "notebooks/01_load_raw_ds007591_with_mne.ipynb"]:
        if not (pkg / rel).exists():
            fail(f"Dataset 01 package missing {rel}")


def main() -> None:
    if not PACKAGES.exists():
        fail("Missing kaggle_packages directory.")
    validate_json_files(PACKAGES)
    validate_jsonl_files(PACKAGES)
    validate_no_artifacts(PACKAGES)
    validate_benchmark()
    validate_ds007591_if_present()
    print("Kaggle package validation passed.")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
