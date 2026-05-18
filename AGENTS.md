# NeuroBench-Gemma Agent Instructions

This repository is a Kaggle-first hackathon prototype for the Gemma 4 Good Hackathon.

## Commands

```bash
pip install -r requirements.txt
python3 scripts/build_neurobench_assets.py
python3 scripts/validate_neurobench.py
python3 scripts/run_smoke_benchmark.py
python3 scripts/score_groundedness.py scoring/model_outputs_smoke.jsonl
python3 scripts/validate_kaggle_packages.py
python3 app/neurochat_cli.py --session session_002 --question "Should the BCI execute this command?"
```

## Constraints

- Synthetic session data only.
- No external API calls from benchmark or notebook code.
- Do not add real patient data or private EEG recordings.
- Every synthetic session must include `source_type`, `author`, `license`, and `derivation_notes`.
- Outputs must use non-diagnostic language and avoid claims of mind reading or pure thought decoding.
- The smoke leaderboard is a pipeline test, not a real model evaluation claim.
- Kaggle credentials must come from `KAGGLE_USERNAME` and `KAGGLE_API_TOKEN`; never hardcode tokens in tracked files.
- `kaggle_packages/` is the only uploadable package root. `data_sources/` is local staging only.

## Canonical Layout

See `docs/REPOSITORY_LAYOUT.md`.
