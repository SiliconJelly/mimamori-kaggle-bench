#!/usr/bin/env python3
"""Package one real ds007591 BIDS run for Kaggle."""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_CANDIDATES = [
    ROOT / "data_sources" / "ds007591_openneuro",
    ROOT / "data_sources" / "ds007591_openneuro_partial",
]
OUT = ROOT / "kaggle_packages" / "japaneeg-ds007591-raw-eeg-emg-mini"
RUN_PREFIX = "sub-1_ses-20230511_task-minimallyovert_acq-calibration_run-01"
RUN_DIR = Path("sub-1/ses-20230511/eeg")


def source_root() -> Path:
    for root in SOURCE_CANDIDATES:
        if (root / "dataset_description.json").exists():
            return root
    raise SystemExit("No ds007591 source found. Run scripts/fetch_japaneeg_ds007591.sh first.")


def require_real_file(path: Path) -> None:
    if not path.exists():
        raise SystemExit(f"Missing or broken file: {path}")
    if path.is_symlink():
        raise SystemExit(f"Refusing broken or symlinked raw file for upload: {path}")
    if path.stat().st_size == 0:
        raise SystemExit(f"Refusing empty raw file: {path}")


def copy_file(src: Path, dst: Path) -> None:
    require_real_file(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_checksums() -> None:
    rows = []
    for path in sorted((OUT / "raw").rglob("*")):
        if path.is_file():
            rows.append({"path": str(path.relative_to(OUT)), "size_bytes": path.stat().st_size, "sha256": sha256(path)})
    out_path = OUT / "provenance" / "checksums_sha256.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["path", "size_bytes", "sha256"])
        writer.writeheader()
        writer.writerows(rows)


def build_notebook() -> None:
    nb = {
        "cells": [
            {"cell_type": "markdown", "metadata": {}, "source": ["# Load JapanEEG ds007591 Raw EDF With MNE\n"]},
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "from pathlib import Path\n",
                    "import pandas as pd\n",
                    "import mne\n",
                    "\n",
                    "ROOT = Path('/kaggle/input/japaneeg-ds007591-raw-eeg-emg-mini/raw/ds007591')\n",
                    "if not ROOT.exists():\n",
                    "    ROOT = Path.cwd() / 'raw' / 'ds007591'\n",
                    "edf_path = next(ROOT.rglob('*_eeg.edf'))\n",
                    "events_path = Path(str(edf_path).replace('_eeg.edf', '_events.tsv'))\n",
                    "raw = mne.io.read_raw_edf(edf_path, preload=False, verbose=False)\n",
                    "events = pd.read_csv(events_path, sep='\\t')\n",
                    "print(raw)\n",
                    "print(events.head())\n",
                ],
            },
        ],
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    write_json(OUT / "notebooks" / "01_load_raw_ds007591_with_mne.ipynb", nb)


def main() -> None:
    src_root = source_root()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "raw" / "ds007591").mkdir(parents=True)

    for top in ["dataset_description.json", "participants.tsv"]:
        copy_file(src_root / top, OUT / "raw" / "ds007591" / top)

    for suffix in ["_eeg.edf", "_events.tsv", "_channels.tsv", "_eeg.json"]:
        copy_file(src_root / RUN_DIR / f"{RUN_PREFIX}{suffix}", OUT / "raw" / "ds007591" / RUN_DIR / f"{RUN_PREFIX}{suffix}")
    for sidecar in ["sub-1_ses-20230511_electrodes.tsv", "sub-1_ses-20230511_coordsystem.json"]:
        src = src_root / RUN_DIR / sidecar
        if src.exists() and not src.is_symlink():
            copy_file(src, OUT / "raw" / "ds007591" / RUN_DIR / sidecar)

    write_json(
        OUT / "dataset-metadata.json",
        {
            "title": "JapanEEG ds007591 Raw EEG/EMG Mini: 5-Word BCI Speech Dataset",
            "id": "tanjimnirjhor/japaneeg-ds007591-raw-eeg-emg-mini",
            "licenses": [{"name": "CC-BY-4.0"}],
            "subtitle": "Raw BIDS EEG/EMG subset from ARAYA JapanEEG for BCI command-decoding and medical LLM safety testing",
            "description": "A raw BIDS-preserved mini subset of JapanEEG Dataset 01 / OpenNeuro ds007591. Includes 128-channel EEG with EMG/EOG metadata for a 5-word Japanese color-command speech task. Intended for EEG/BCI research, Kaggle starter notebooks, RAG benchmarking, and medical LLM safety evaluation. Not for diagnosis, re-identification, or mind-reading claims.",
        },
    )
    write_text(
        OUT / "README.md",
        """
# JapanEEG ds007591 Raw EEG/EMG Mini

Small raw EEG/EMG subset from JapanEEG Dataset 01 / OpenNeuro ds007591, originally provided by ARAYA / JapanEEG.

Included run: `sub-1/ses-20230511`, minimally overt calibration run 01.

This dataset is intended for EEG/BCI research, Kaggle notebook prototyping, BCI command reliability testing, EEG vs EMG artifact reasoning, RAG benchmark construction, and medical LLM safety evaluation.

Not intended for clinical diagnosis, medical decision-making, re-identification, mind-reading claims, surveillance, or biometric profiling.
""",
    )
    write_json(
        OUT / "provenance" / "source_urls.json",
        {
            "dataset": "JapanEEG Dataset 01 / OpenNeuro ds007591",
            "source_project": "JapanEEG by ARAYA",
            "source_repo": "https://github.com/arayabrain/uhd-gmail-public",
            "source_site": "https://japaneeg.araya.org/",
            "openneuro": "https://openneuro.org/datasets/ds007591",
            "license_used_for_kaggle": "CC-BY-4.0 based on official JapanEEG legal page",
            "clinical_use": False,
            "reidentification_allowed": False,
        },
    )
    write_text(
        OUT / "docs" / "safety_and_license.md",
        """
# Safety And License

Use this dataset for research and benchmark prototyping only. Model outputs must be framed as classifier predictions or non-diagnostic research proxies. Do not claim diagnosis, mind reading, re-identification, or clinical decision-making.

JapanEEG's legal page states datasets are released under CC BY 4.0. Attribute JapanEEG / ARAYA and cite the original dataset and paper.
""",
    )
    write_text(OUT / "docs" / "kaggle_tags.md", "neuroscience, eeg, bci, brain-computer-interface, medical-ai, llm, rag, mne, bids, japan, speech-decoding")
    write_text(
        OUT / "docs" / "file_inventory.md",
        """
# File Inventory

- `raw/ds007591/dataset_description.json`: BIDS dataset metadata.
- `raw/ds007591/participants.tsv`: participant table from the source dataset.
- `*_eeg.edf`: raw EEG/EMG/EOG/DISPLAY/MIC/TRIGGER recording.
- `*_events.tsv`: trial-level event annotations.
- `*_channels.tsv`: channel names, types, units, and status.
- `*_eeg.json`: EEG sidecar metadata.
- `sub-1_ses-20230511_electrodes.tsv`: electrode coordinates.
- `sub-1_ses-20230511_coordsystem.json`: coordinate-system metadata.
- `provenance/checksums_sha256.csv`: file sizes and SHA256 hashes.
- `provenance/source_urls.json`: original source and license references.
- `provenance/mne_validation_report.json`: generated by `scripts/validate_raw_ds007591_package.py` after local MNE validation.
""",
    )
    build_notebook()
    write_checksums()
    print(f"Packaged {OUT}")


if __name__ == "__main__":
    main()
