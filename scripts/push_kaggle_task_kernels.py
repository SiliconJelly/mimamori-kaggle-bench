#!/usr/bin/env python3
"""Push all Measuring AGI task kernels from ``.kaggle_upload/notebooks/*``.

Copies authoring notebooks from ``datasets/notebooks/`` and mirrors ``docs/`` into
``.kaggle_upload/docs/`` for optional Kaggle docs datasets.

Requires ``KAGGLE_API_TOKEN`` (or standard ``~/.kaggle/kaggle.json``) in the
environment where this script runs. Does not read secrets from the repo.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / ".kaggle_upload" / "notebooks"
RUNTIME_SRC = ROOT / ".kaggle_upload" / "runtime" / "src"
AUTHORING_NB = ROOT / "datasets" / "notebooks"
DOCS_SRC = ROOT / "docs"
DOCS_DST = ROOT / ".kaggle_upload" / "docs"

# Repo notebooks use underscores; Kaggle kernel ``code_file`` uses hyphens matching the slug.
KERNEL_UPLOADS: list[tuple[str, str, str]] = [
    ("task_false_belief", "task_false_belief.ipynb", "task-false-belief.ipynb"),
    ("task_hybrid_social_arc", "task_hybrid_social_arc.ipynb", "task-hybrid-social-arc.ipynb"),
    ("task_metacognitive_social", "task_metacognitive_social.ipynb", "task-metacognitive-social.ipynb"),
    # Canonical Kaggle slug (``task-reading-the-air`` returns save_kernel "Notebook not found"; new ref works).
    ("task_reading_the_air", "task_reading_the_air.ipynb", "task-mimamori-reading-air.ipynb"),
]


def sync_upload_bundle() -> None:
    """Mirror ``src/``, ``docs/*.md``, and task ``.ipynb`` files into ``.kaggle_upload``."""
    if RUNTIME_SRC.parent.is_dir():
        subprocess.run(
            ["rsync", "-a", "--delete", str(ROOT / "src") + "/", str(RUNTIME_SRC) + "/"],
            check=True,
        )
    if DOCS_SRC.is_dir():
        DOCS_DST.mkdir(parents=True, exist_ok=True)
        for md in sorted(DOCS_SRC.glob("*.md")):
            shutil.copy2(md, DOCS_DST / md.name)
        readme = ROOT / "README.md"
        if readme.is_file():
            shutil.copy2(readme, DOCS_DST / "README.md")
        data_docs = ROOT / "datasets" / "data"
        for name in ("ANNOTATION_RUBRIC.md", "SCORING_SPEC.md", "DATASET_TRIAGE.md"):
            src = data_docs / name
            if src.is_file():
                shutil.copy2(src, DOCS_DST / name)
    for folder, src_name, kaggle_name in KERNEL_UPLOADS:
        dest_dir = NOTEBOOKS / folder
        if not dest_dir.is_dir():
            continue
        src_nb = AUTHORING_NB / src_name
        if src_nb.is_file():
            shutil.copy2(src_nb, dest_dir / kaggle_name)
        meta = dest_dir / "kernel-metadata.json"
        if meta.is_file():
            data = json.loads(meta.read_text(encoding="utf-8"))
            if data.get("code_file") != kaggle_name:
                data["code_file"] = kaggle_name
                meta.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    if not NOTEBOOKS.is_dir():
        print("Missing", NOTEBOOKS, file=sys.stderr)
        return 1
    sync_upload_bundle()
    dirs = sorted(p for p in NOTEBOOKS.iterdir() if p.is_dir() and (p / "kernel-metadata.json").is_file())
    if not dirs:
        print("No kernel directories under", NOTEBOOKS, file=sys.stderr)
        return 1
    for i, d in enumerate(dirs):
        if i:
            time.sleep(45)
        r = subprocess.run(
            ["kaggle", "kernels", "push", "-p", str(d)],
            capture_output=True,
            text=True,
        )
        print(f"--- {d.name} ---")
        print((r.stdout or r.stderr).strip())
        if r.returncode != 0:
            return r.returncode
    return 0


if __name__ == "__main__":
    if not os.environ.get("KAGGLE_API_TOKEN", "").strip():
        try:
            import json

            cfg = Path.home() / ".kaggle" / "kaggle.json"
            if cfg.is_file():
                data = json.loads(cfg.read_text(encoding="utf-8"))
                key = (data.get("key") or "").strip()
                if key:
                    os.environ["KAGGLE_API_TOKEN"] = key
        except OSError:
            pass
    if not os.environ.get("KAGGLE_API_TOKEN", "").strip():
        print(
            "No API credentials: set KAGGLE_API_TOKEN or create ~/.kaggle/kaggle.json",
            file=sys.stderr,
        )
        sys.exit(1)
    raise SystemExit(main())
