#!/usr/bin/env python3
"""Package a JapanEEG open-vocabulary raw subset only when real BIDS files exist."""

from __future__ import annotations

import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data_sources" / "JapanEEG_repo" / "data" / "ds007600"
OUT = ROOT / "kaggle_packages" / "japaneeg-openvocab-raw-eeg-emg-mini"


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    edfs = sorted(SOURCE.rglob("*_eeg.edf")) if SOURCE.exists() else []
    if not edfs:
        raise SystemExit(
            "No real open-vocabulary EDF files found. Run scripts/fetch_japaneeg_openvocab_subset.sh before packaging Dataset 02."
        )
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SOURCE, OUT / "raw" / "ds007600", ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".DS_Store"))
    write_json(
        OUT / "dataset-metadata.json",
        {
            "title": "JapanEEG Open-Vocabulary Raw EEG/EMG Mini",
            "id": "tanjimnirjhor/japaneeg-openvocab-raw-eeg-emg-mini",
            "licenses": [{"name": "CC-BY-4.0"}],
            "subtitle": "Raw Japanese sentence reading EEG/EMG subset from JapanEEG",
            "description": "Mini raw BIDS subset for open-vocabulary Japanese sentence reading EEG/EMG. The source repository describes OpenNeuro ds007602 while the loader code uses data/ds007600; this discrepancy is documented for reproducibility.",
        },
    )
    (OUT / "README.md").write_text(
        "# JapanEEG Open-Vocabulary Raw EEG/EMG Mini\n\nDocuments the ds007602 vs data/ds007600 naming discrepancy from the source repository.\n",
        encoding="utf-8",
    )
    print(f"Packaged {OUT}")


if __name__ == "__main__":
    main()
