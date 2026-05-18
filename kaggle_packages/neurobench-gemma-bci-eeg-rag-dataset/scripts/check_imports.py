#!/usr/bin/env python3
"""Verify NeuroBench-Gemma imports from source and from the Kaggle package."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_SRC = ROOT / "kaggle_packages" / "neurobench-gemma-bci-eeg-rag-dataset" / "src"


def run_import(src_path: Path) -> None:
    code = (
        "import sys; "
        f"sys.path.insert(0, {str(src_path)!r}); "
        "from neurobench_gemma.rag import TinyRetriever; "
        "from neurobench_gemma.scoring import score_output; "
        "from neurobench_gemma.demo import build_demo_response; "
        "print('ok')"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


def main() -> None:
    run_import(ROOT / "src")
    if not PACKAGE_SRC.exists():
        raise SystemExit(f"Missing package src folder: {PACKAGE_SRC}")
    run_import(PACKAGE_SRC)
    print("Import checks passed.")


if __name__ == "__main__":
    main()
