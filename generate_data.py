#!/usr/bin/env python3
"""Single non-interactive build entrypoint for NeuroBench-Gemma."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def run(args: list[str]) -> None:
    subprocess.run(args, cwd=ROOT, check=True)


def main() -> None:
    if os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY"):
        run([sys.executable, "scripts/setup_kaggle_auth.py"])
    else:
        print("KAGGLE_API_TOKEN not set; skipping local Kaggle auth generation.")

    run([sys.executable, "scripts/build_neurobench_assets.py"])
    run([sys.executable, "scripts/validate_neurobench.py"])
    run([sys.executable, "scripts/run_smoke_benchmark.py"])
    run([sys.executable, "scripts/score_groundedness.py", "scoring/model_outputs_smoke.jsonl"])
    print("NeuroBench-Gemma data generation complete.")


if __name__ == "__main__":
    main()
