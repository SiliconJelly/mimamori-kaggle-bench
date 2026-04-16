# Kaggle Upload Manifest

## Primary Kaggle Surface

Use the four task-specific notebooks in `kaggle_tasks/` as the primary Kaggle entry
surface:

- `kaggle_tasks/task_false_belief_transfer.ipynb`
- `kaggle_tasks/task_reading_the_air_transfer.ipynb`
- `kaggle_tasks/task_hybrid_social_arc.ipynb`
- `kaggle_tasks/task_metacognitive_social.ipynb`

Treat `notebooks/kaggle_hybrid_agi_benchmark.ipynb` as a combined narrative notebook.
It should not be the first upload target unless you specifically want the all-in-one
walkthrough.

## Required Kaggle Assets

Create these Kaggle datasets:

1. `mimamori-bench-runtime`
Contains:
- `src/`

2. `mimamori-bench-data`
Contains:
- `hybrid_social_arc_eval.csv`

Recommended path on Kaggle:
- `/kaggle/input/mimamori-bench-data/hybrid_social_arc_eval.csv`

## Optional Kaggle Assets

3. `mimamori-bench-docs`
Contains:
- `README.md`
- `docs/writeup.md`
- `data/ANNOTATION_RUBRIC.md`
- `data/SCORING_SPEC.md`

4. Model datasets, only for the models you will actually run:
- `mimamori-shisa-model`
- `mimamori-rakuten-mini-model`
- `mimamori-gemma-judge-model`

Leave larger registry placeholders unattached until their Kaggle hardware fit and
accessibility have been verified.

## Notebook Attachment Pattern

For each Kaggle notebook:

1. Add notebook file: one of the four `kaggle_tasks/*.ipynb` notebooks
2. Attach dataset: `mimamori-bench-runtime`
3. Attach dataset: `mimamori-bench-data`
4. Attach model dataset only if needed for the selected run

Expected runtime locations:

- `/kaggle/input/mimamori-bench-runtime/src/...`
- `/kaggle/input/mimamori-bench-data/hybrid_social_arc_eval.csv`
- `/kaggle/input/<model-dataset>/...`
- `/kaggle/working/qualitative_traces_export.csv`
- `/kaggle/working/dual_track_reports/...`

## Recommended First Kaggle Pass

Start with:

- `MODEL_MODE = "shisa"`
- `MODEL_MODE = "rakuten_mini"`

Defer `edge_matrix` until the first Kaggle pass confirms that:

- attached model datasets resolve correctly
- the selected GPU can load the models
- Track A completes without runtime instability

## Publication Checklist

- The notebook imports resolve from `/kaggle/input/.../src`
- The eval CSV resolves from `mimamori-bench-data`
- Track A runs deterministically with `task.evaluate()`
- `qualitative_traces_export.csv` is written to `/kaggle/working`
- The Track B judge remains optional by default
- Public docs reference `eval_v4_81items_20260416`

Before uploading, run:

```bash
python3 scripts/validate_kaggle_bundle.py
```

This performs a local structure check over the notebooks, runtime files, and eval CSV
so Kaggle debugging starts from a clean bundle.

## Why This Split

This structure matches the current notebook runtime assumptions and keeps Kaggle
debugging simple:

- code changes can be published by updating `mimamori-bench-runtime`
- dataset revisions can be published by updating `mimamori-bench-data`
- model attachments remain independent of benchmark code and data
