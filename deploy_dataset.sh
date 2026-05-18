#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export KAGGLE_CONFIG_DIR="${KAGGLE_CONFIG_DIR:-$ROOT_DIR/.kaggle_auth}"

if [[ ! -f "$KAGGLE_CONFIG_DIR/kaggle.json" ]]; then
  echo "Kaggle auth file missing; creating from KAGGLE_USERNAME/KAGGLE_API_TOKEN."
  python3 "$ROOT_DIR/scripts/setup_kaggle_auth.py"
fi

if [[ ! -f "$KAGGLE_CONFIG_DIR/kaggle.json" ]]; then
  echo "Error: $KAGGLE_CONFIG_DIR/kaggle.json missing."
  exit 1
fi

chmod 700 "$KAGGLE_CONFIG_DIR"
chmod 600 "$KAGGLE_CONFIG_DIR/kaggle.json"

DATASET_DIR="$ROOT_DIR/kaggle_packages/neurobench-gemma-bci-eeg-rag-dataset"
if [[ ! -f "$DATASET_DIR/dataset-metadata.json" ]]; then
  echo "Error: dataset-metadata.json missing from $DATASET_DIR."
  exit 1
fi

echo "Validating dataset structure..."
python3 "$ROOT_DIR/scripts/validate_neurobench.py"

echo "Pushing dataset to Kaggle..."
cd "$DATASET_DIR"
if kaggle datasets create -p . --dir-mode zip; then
  echo "Dataset creation initiated."
else
  echo "Create failed; attempting dataset version update."
  kaggle datasets version -p . -m "Update NeuroBench-Gemma RAG dataset" --dir-mode zip
fi
