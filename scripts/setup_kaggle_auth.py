#!/usr/bin/env python3
"""Create an isolated Kaggle config from environment variables."""

from __future__ import annotations

import json
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUTH_DIR = ROOT / ".kaggle_auth"
AUTH_PATH = AUTH_DIR / "kaggle.json"


def main() -> None:
    username = os.environ.get("KAGGLE_USERNAME", "tanjimmohamednirjhor").strip()
    token = os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY")
    if not token:
        raise SystemExit(
            "KAGGLE_API_TOKEN is not set. Export it before deploying; credentials are not hardcoded into this repo."
        )

    AUTH_DIR.mkdir(mode=0o700, exist_ok=True)
    AUTH_DIR.chmod(0o700)
    AUTH_PATH.write_text(json.dumps({"username": username, "key": token.strip()}) + "\n", encoding="utf-8")
    AUTH_PATH.chmod(0o600)
    print(f"Kaggle auth written to {AUTH_PATH}")
    print(f"Export KAGGLE_CONFIG_DIR={AUTH_DIR}")


if __name__ == "__main__":
    main()
