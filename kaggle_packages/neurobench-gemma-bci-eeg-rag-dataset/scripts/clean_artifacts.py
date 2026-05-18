#!/usr/bin/env python3
"""Remove non-uploadable artifacts from generated package directories."""

from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TARGETS = [ROOT / "kaggle_packages", ROOT / "kaggle_dataset"]
BAD_NAMES = {".DS_Store", "__pycache__", ".ipynb_checkpoints", ".git", ".datalad", ".venv"}


def main() -> None:
    removed = []
    for root in TARGETS:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True):
            if path.name not in BAD_NAMES:
                continue
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink(missing_ok=True)
            removed.append(path)
    for root in TARGETS:
        if root.exists():
            for path in sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                if path.is_dir() and not any(path.iterdir()):
                    path.rmdir()
                    removed.append(path)
    print(f"Removed {len(removed)} artifact paths.")


if __name__ == "__main__":
    main()
