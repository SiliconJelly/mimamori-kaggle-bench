#!/usr/bin/env python3
"""Validate the packaged ds007591 mini dataset with MNE and pandas."""

from __future__ import annotations

import json
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "kaggle_packages" / "japaneeg-ds007591-raw-eeg-emg-mini"


def main() -> None:
    os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache" / "matplotlib"))
    import mne
    import pandas as pd

    bids_root = PKG / "raw" / "ds007591"
    edf = next(bids_root.rglob("*_eeg.edf"))
    events = Path(str(edf).replace("_eeg.edf", "_events.tsv"))
    channels = Path(str(edf).replace("_eeg.edf", "_channels.tsv"))

    raw = mne.io.read_raw_edf(edf, preload=False, verbose=False)
    events_df = pd.read_csv(events, sep="\t")
    channels_df = pd.read_csv(channels, sep="\t")
    report = {
        "edf": str(edf.relative_to(PKG)),
        "events": str(events.relative_to(PKG)),
        "channels": str(channels.relative_to(PKG)),
        "n_channels": len(raw.ch_names),
        "sampling_frequency_hz": raw.info["sfreq"],
        "duration_sec": raw.n_times / raw.info["sfreq"],
        "events_rows": len(events_df),
        "channels_rows": len(channels_df),
        "first_event_columns": list(events_df.columns),
        "expected_eeg_channels": 128,
        "expected_total_channels": 139,
        "status": "passed",
    }
    if report["n_channels"] != 139:
        raise AssertionError(f"Expected 139 channels, found {report['n_channels']}")
    if report["events_rows"] == 0:
        raise AssertionError("Expected non-empty events.tsv")
    out = PKG / "provenance" / "mne_validation_report.json"
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
