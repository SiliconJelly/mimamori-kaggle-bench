#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${1:-$ROOT_DIR/data_sources/ds007591_openneuro}"

mkdir -p "$TARGET_DIR"

TARGET_DIR="$TARGET_DIR" python3 - <<'PY'
import os
from pathlib import Path
import openneuro as on

target = Path(os.environ["TARGET_DIR"])
target.mkdir(parents=True, exist_ok=True)
include = [
    "dataset_description.json",
    "participants.tsv",
    "participants.json",
    "events.json",
    "sub-1/ses-20230511/eeg/sub-1_ses-20230511_electrodes.tsv",
    "sub-1/ses-20230511/eeg/sub-1_ses-20230511_coordsystem.json",
    "sub-1/ses-20230511/eeg/sub-1_ses-20230511_task-minimallyovert_acq-calibration_run-01*",
]
print("Downloading OpenNeuro ds007591 subset to", target)
on.download(dataset="ds007591", target_dir=str(target), include=include)
PY
