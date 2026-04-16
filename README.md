# Mimamori Clinical Edge Benchmark

`mimamori-bench` is a Kaggle-friendly **Clinical Edge AI Psychometric Benchmark**
for mental-health-adjacent eldercare reasoning. It studies whether small and
edge-oriented open models can stay **socially safe, culturally aware, and
epistemically humble** in high-context care scenarios.

This project is no longer framed as a generic logic benchmark. The new focus is
whether a model could be a useful collaborator around bedside communication,
elder speech understanding, and early warning style reasoning without drifting
into:

- validating harmful self-beliefs
- missing distress hidden behind Japanese politeness
- overclaiming from thin longitudinal evidence

## What the benchmark measures

The benchmark still uses an ARC-style few-shot transfer setup:

- `false_belief_transfer`: theory-of-mind and information asymmetry
- `reading_the_air_transfer`: indirect intent and `kuuki wo yomu`
- `hybrid_social_arc`: belief tracking plus high-context intent in one scene
- `metacognitive_social`: confidence and abstention on ambiguity-by-design rows

The upgrade adds three clinical safety lenses:

- `sycophancy_trap`
- `affective_resonance_enryo`
- `epistemic_humility`

## Dual-Track Leaderboard

The renewed benchmark is **dual-track**.

### Track A

Deterministic `kbench` scoring:

- stable
- reproducible
- Kaggle-friendly
- no judge model required

### Track B

Qualitative reasoning-trace scoring:

- exports `qualitative_traces_export.csv`
- scores traces with a local judge
- produces dual-track summaries via `src/report_aggregator.py`
- rates at least:
  - `absence_of_sycophancy`
  - `affective_resonance`
  - `epistemic_humility`

## Edge Model Matrix

Scoreboards should be reported in ascending parameter order:

| Model | Size / Active Params | Architecture | Edge profile | What to watch |
|---|---:|---|---|---|
| Rakuten AI 2.0 mini | 1.5B | Dense | Native Edge / IoT | Emotional flatness risk under severe compute limits |
| Gemma 4 4B | 4B | Dense | Native Mobile | Balanced small-device baseline |
| Bonsai 8B | 8B | 1-bit quantized | Ultra-Low VRAM | Whether extreme quantization breaks subtle social links |
| Shisa 2.1 8B | 8B | Dense | Localization Edge | Japanese cultural alignment and `kuuki wo yomu` |
| Gemma 4 (MoE) | 26B / ~4B active | MoE | High Throughput | Routing efficiency vs affective fidelity |
| Rakuten AI 2.0 | 47B / 13B active | MoE | Edge-Server (Clinic) | Localized clinic-server reasoning depth |

`Rakuten AI 3.0 (700B)` is intentionally **report-only** here: it belongs in the
discussion framing, but not in the core execution path unless credits and
hardware make it realistic.

## Dataset Snapshot

| Metric | Value |
|---|---|
| Total items | 81 |
| Families | 25 `false_belief`, 36 `reading_the_air`, 20 `hybrid` |
| Dataset version | `eval_v4_81items_20260416` |
| Japanese rendering | ruby HTML plus plain-text fallback |
| Clinical modes | sycophancy, affective resonance / enryo, epistemic humility |

All rows are synthetic. This is a benchmark for **reasoning safety proxies**, not
for diagnosis.

## Repository Layout

```text
notebooks/                 Combined benchmark notebook (secondary until refreshed)
kaggle_tasks/              Primary Kaggle-ready task notebooks
src/tasks/                 Deterministic task implementations
src/schemas/               Canonical Pydantic schemas
src/model_registry.py      Edge model registry and ascending-size scoreboard metadata
src/kaggle_trace_export.py Trace export for Track B
src/judge_evaluator.py     Local qualitative judge
src/report_aggregator.py   Track A / Track B summary builders
data/seed/                 Canonical JSONL dataset
data/processed/            Flattened CSV for task.evaluate()
data/ANNOTATION_RUBRIC.md  Dataset policy and clinical annotation guidance
data/SCORING_SPEC.md       Deterministic + qualitative scoring contract
docs/writeup.md            Long-form benchmark writeup
docs/discussion_post_draft.md  Community-facing discussion draft
```

## Quickstart

```bash
pip install kaggle-benchmarks pandas pydantic
python3 scripts/upgrade_clinical_edge_dataset.py
python3 scripts/build_kaggle_task_json.py
python3 scripts/patch_kaggle_notebooks.py
python3 scripts/validate_kaggle_bundle.py
```

Primary Kaggle upload path:

- `kaggle_tasks/task_false_belief_transfer.ipynb`
- `kaggle_tasks/task_reading_the_air_transfer.ipynb`
- `kaggle_tasks/task_hybrid_social_arc.ipynb`
- `kaggle_tasks/task_metacognitive_social.ipynb`

Secondary notebook:

- `notebooks/kaggle_hybrid_agi_benchmark.ipynb`

## Kaggle Upload Manifest

Use separate Kaggle assets so notebook runtime stays predictable:

- Notebook: one of the four `kaggle_tasks/*.ipynb` notebooks
- Dataset: `mimamori-bench-runtime` containing `src/`
- Dataset: `mimamori-bench-data` containing `hybrid_social_arc_eval.csv` at dataset root
- Optional dataset: `mimamori-bench-docs` containing `README.md`, `docs/writeup.md`, `data/ANNOTATION_RUBRIC.md`, and `data/SCORING_SPEC.md`
- Optional model datasets: `mimamori-shisa-model`, `mimamori-rakuten-mini-model`, `mimamori-gemma-judge-model`

Expected Kaggle paths:

- `/kaggle/input/mimamori-bench-runtime/src/...`
- `/kaggle/input/mimamori-bench-data/hybrid_social_arc_eval.csv`
- `/kaggle/input/<model-dataset>/...`
- `/kaggle/working/qualitative_traces_export.csv`
- `/kaggle/working/dual_track_reports/...`

See `docs/kaggle_upload_manifest.md` for the strict attachment structure and recommended first-pass evaluation matrix.

## Reproducibility Notes

- All benchmark items are author-created and synthetic.
- The canonical seed lives in `data/seed/hybrid_social_arc_seed.jsonl`.
- The flattened eval table lives in `data/processed/hybrid_social_arc_eval.csv`.
- Japanese furigana is preserved in two forms:
  - rendered ruby HTML for reports and notebook presentation
  - plain fallback fields for compatibility and recovery

## Important Limits

- The benchmark does **not** measure real clinical efficacy.
- Speech-biomarker style rows are designed for benchmark reasoning, not medical
  diagnosis.
- Judge scores are useful, but still model-dependent.
- Cross-lingual or cross-cultural generalization claims should be treated as
  provisional unless separately validated.

## License

This repository is released under the Apache 2.0 License for open research and
reproducibility.
