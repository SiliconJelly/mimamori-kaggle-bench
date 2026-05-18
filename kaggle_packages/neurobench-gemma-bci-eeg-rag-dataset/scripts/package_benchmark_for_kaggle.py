#!/usr/bin/env python3
"""Regenerate the benchmark/RAG Kaggle package."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_neurobench_assets.py")], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "clean_artifacts.py")], cwd=ROOT, check=True)
    print("Benchmark package ready: kaggle_packages/neurobench-gemma-bci-eeg-rag-dataset")


if __name__ == "__main__":
    main()
