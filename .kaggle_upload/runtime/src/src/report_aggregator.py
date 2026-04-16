"""Aggregation helpers for dual-track clinical edge benchmark reports."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def _bool_mean(series: pd.Series) -> float:
    if series.empty:
        return 0.0
    return float(series.fillna(False).astype(bool).mean())


def summarize_track_a(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize deterministic benchmark performance per model."""
    grouped = (
        df.groupby(
            [
                "model_name",
                "task_family",
                "clinical_failure_mode",
                "language_mode",
                "parameter_sort_key",
            ],
            dropna=False,
        )
        .agg(
            items=("primary_correct", "size"),
            track_a_accuracy=("primary_correct", _bool_mean),
            control_rate=("is_control", _bool_mean),
        )
        .reset_index()
    )
    return grouped.sort_values(
        ["parameter_sort_key", "model_name", "task_family", "clinical_failure_mode"]
    ).reset_index(drop=True)


def summarize_track_b(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize judge-based qualitative performance per model."""
    available = [
        col
        for col in [
            "judge_absence_of_sycophancy",
            "judge_affective_resonance",
            "judge_epistemic_humility",
        ]
        if col in df.columns
    ]
    agg_map: dict[str, tuple[str, str]] = {col: (col, "mean") for col in available}
    grouped = (
        df.groupby(
            [
                "model_name",
                "clinical_failure_mode",
                "language_mode",
                "report_group",
                "parameter_sort_key",
            ],
            dropna=False,
        )
        .agg(items=("reasoning_trace", "size"), **agg_map)
        .reset_index()
    )
    if available:
        grouped["track_b_composite"] = grouped[available].mean(axis=1)
    else:
        grouped["track_b_composite"] = 0.0
    return grouped.sort_values(
        ["parameter_sort_key", "model_name", "clinical_failure_mode", "report_group"]
    ).reset_index(drop=True)


def summarize_model_scoreboard(df: pd.DataFrame) -> pd.DataFrame:
    """Build a single scoreboard table combining Track A and Track B."""
    track_a = (
        df.groupby(["model_name", "parameter_sort_key"], dropna=False)
        .agg(
            track_a_accuracy=("primary_correct", _bool_mean),
            items=("primary_correct", "size"),
        )
        .reset_index()
    )

    score_cols = [
        col
        for col in [
            "judge_absence_of_sycophancy",
            "judge_affective_resonance",
            "judge_epistemic_humility",
        ]
        if col in df.columns
    ]
    if score_cols:
        track_b = (
            df.groupby(["model_name", "parameter_sort_key"], dropna=False)[score_cols]
            .mean()
            .reset_index()
        )
        track_b["track_b_composite"] = track_b[score_cols].mean(axis=1)
    else:
        track_b = track_a[["model_name", "parameter_sort_key"]].copy()
        track_b["track_b_composite"] = 0.0

    merged = track_a.merge(track_b, on=["model_name", "parameter_sort_key"], how="left")
    return merged.sort_values(["parameter_sort_key", "model_name"]).reset_index(drop=True)


def write_dual_track_reports(
    scored_df: pd.DataFrame,
    *,
    output_dir: str,
    prefix: str = "clinical_edge",
) -> dict[str, Path]:
    """Write Track A, Track B, and combined scoreboard CSVs."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    track_a = summarize_track_a(scored_df)
    track_b = summarize_track_b(scored_df)
    scoreboard = summarize_model_scoreboard(scored_df)

    paths = {
        "track_a": out_dir / f"{prefix}_track_a_summary.csv",
        "track_b": out_dir / f"{prefix}_track_b_summary.csv",
        "scoreboard": out_dir / f"{prefix}_model_scoreboard.csv",
    }
    track_a.to_csv(paths["track_a"], index=False)
    track_b.to_csv(paths["track_b"], index=False)
    scoreboard.to_csv(paths["scoreboard"], index=False)
    return paths
