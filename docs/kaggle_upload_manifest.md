# Kaggle Upload Manifest

## Primary Kaggle Surface

Use the four task-specific notebooks in `datasets/notebooks/` as the primary Kaggle entry
surface:

- `datasets/notebooks/task_false_belief.ipynb`
- `datasets/notebooks/task_reading_the_air.ipynb`
- `datasets/notebooks/task_hybrid_social_arc.ipynb`
- `datasets/notebooks/task_metacognitive_social.ipynb`

Treat `datasets/notebooks/kaggle_hybrid_agi_benchmark.ipynb` as a combined narrative notebook.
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
Contains (from repo):
- `README.md`
- `docs/writeup.md`
- `datasets/data/ANNOTATION_RUBRIC.md`
- `datasets/data/SCORING_SPEC.md`

4. Model datasets, only for the models you will actually run:
- `mimamori-shisa-model`
- `mimamori-gemma-judge-model`

Leave larger registry placeholders unattached until their Kaggle hardware fit and
accessibility have been verified.

## Notebook Attachment Pattern

For each Kaggle notebook:

1. Add notebook file: one of the four `datasets/notebooks/task_*.ipynb` notebooks
2. Attach dataset: `mimamori-bench-runtime`
3. Attach dataset: `mimamori-bench-data`
4. Attach model dataset only if needed for the selected run

Expected runtime locations:

- `/kaggle/input/mimamori-bench-runtime/src/...`
- `/kaggle/input/mimamori-bench-data/hybrid_social_arc_eval.csv`
- `/kaggle/input/<model-dataset>/...`
- `/kaggle/working/qualitative_traces_export.csv`
- `/kaggle/working/dual_track_reports/...`

### Mount path variants (read this if imports fail)

Kaggle does **not** always expose datasets as `/kaggle/input/<slug>/`. Common layouts:

| Layout | Example |
|--------|---------|
| Flat slug | `/kaggle/input/mimamori-bench-runtime/src/tasks/hybrid_social_arc.py` |
| Datasets hub | `/kaggle/input/datasets/<owner>/mimamori-bench-runtime/...` |
| Zipped `.kaggle_upload/runtime` | `.../mimamori-bench-runtime/.kaggle_upload/runtime/src/tasks/hybrid_social_arc.py` |

Patched notebooks (`scripts/patch_kaggle_notebooks.py`) resolve these without scanning unrelated competition trees. If resolution still fails, set **`MIMAMORI_RUNTIME_ROOT`** to the directory that **contains** `src/` (often `.../.kaggle_upload/runtime` inside the dataset). Use **`MIMAMORI_DEBUG_INPUT=1`** for a printed scan.

Eval CSV: prefer **`/kaggle/input/mimamori-bench-data/hybrid_social_arc_eval.csv`**; hub paths under **`/kaggle/input/datasets/.../mimamori-bench-data/`** are supported by the patched resolver.

Full tree semantics: **`docs/REPOSITORY_LAYOUT.md`**.

## Recommended First Kaggle Pass

Start with:

- `MODEL_MODE = "edge_matrix"` (four GGUF models: MedGemma 4B IT, Bonsai 8B, Shisa v2.1 Qwen3 8B, Rakuten AI 2.0 8x7B Instruct)
- or `MODEL_MODE = "both"` for a quick two-model pass (Shisa + Bonsai)

Defer full `edge_matrix` until the first Kaggle pass confirms that:

- attached **Kaggle Models** from your profile resolve under `/kaggle/input` (`.gguf` files)
- the selected GPU can load the models
- Track A completes without runtime instability

## `.kaggle_upload` CLI bundle

The directory `.kaggle_upload/notebooks/<task>/` is the push root for
`kaggle kernels push -p …`. Kaggle expects the notebook filename in
`kernel-metadata.json` `code_file` to use **hyphens** (for example
`task-reading-the-air.ipynb`), while the repository keeps underscored copies under
`datasets/notebooks/` for local editing.

Run `python3 scripts/patch_kaggle_notebooks.py`, then
`python3 scripts/push_kaggle_task_kernels.py` (with API credentials in the
environment). The push helper rsyncs `src/` into `.kaggle_upload/runtime/src/`,
mirrors `docs/*.md` and the root `README.md` into `.kaggle_upload/docs/`, and copies
each task notebook to the hyphenated name expected by the API.

The legacy kernel ref `tanjimmohamednirjhor/task-reading-the-air` still resolves
via `GetKernel`, but **`kernels push` returns *Notebook not found*** for that id
even with a freshly pulled bundle (Kaggle-side save path issue). The repository
therefore targets **`tanjimmohamednirjhor/task-mimamori-reading-air`** for CLI
uploads of the reading-the-air notebook (see `.kaggle_upload/notebooks/task_reading_the_air/kernel-metadata.json`).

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
