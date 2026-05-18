#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="${1:-$ROOT_DIR/data_sources/JapanEEG_repo}"

if [[ ! -d "$REPO_DIR" ]]; then
  mkdir -p "$(dirname "$REPO_DIR")"
  git clone https://github.com/Motoshige496/JapanEEG.git "$REPO_DIR"
fi

cd "$REPO_DIR"
uv sync
uv run python -c "from japaneeg.download import download; download(include=['sub-01/ses-20230829/eeg/*run-01*'])"
