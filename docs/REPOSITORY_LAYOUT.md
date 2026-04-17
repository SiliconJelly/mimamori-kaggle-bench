# Repository layout (canonical map)

Single reference for **directories**, **Kaggle roles**, and **what is authoritative vs generated**.

## Top-level layout

```text
datasets/
  README.md                 # How this tree maps to Kaggle Datasets + kernels
  data/                     # Benchmark tables + seed + data-side markdown
    seed/
    processed/
    ANNOTATION_RUBRIC.md
    SCORING_SPEC.md
    DATASET_TRIAGE.md
  notebooks/                # Task + combined Jupyter sources (underscore names)
    task_*.ipynb
    kaggle_hybrid_agi_benchmark.ipynb

docs/                       # Prose, manifest, layout (this file), writeup drafts
models/                     # Model *policy* + tiny metadata only (no GGUF in git)
  README.md
  shisa_model_bundle/

src/                        # Python source of truth (@kbench.task, adapters, schemas)

scripts/                    # patch_notebooks, validate, build task JSON, push kernels

.kaggle_upload/             # Generated/publish bundle for `kaggle kernels push`
  runtime/src/              # rsync mirror of repo `src/`
  notebooks/<task>/         # hyphenated notebook + kernel-metadata.json
  docs/                     # Filled by push script from `docs/*.md` + root `README.md`

Root *.task.json            # Built by scripts/build_kaggle_task_json.py
README.md                   # Contributor entrypoint
CLAUDE.md                   # Agent commands + constraints
```

## Roles vs Kaggle’s `/kaggle/input`

| Repo path | On Kaggle (conceptual) |
|-----------|-------------------------|
| `src/` (via runtime zip) | **`mimamori-bench-runtime`** → import `src.*` after resolver adds parent of `src/` to `sys.path`. |
| `datasets/data/` | **`mimamori-bench-data`** → `hybrid_social_arc_eval.csv` (+ optional seed copies for inspection). |
| `datasets/notebooks/` | **Kernel code** (not a dataset): pushed from `.kaggle_upload/notebooks/`. |
| `docs/` | Optional **`mimamori-bench-docs`** zip; push script mirrors `*.md` into `.kaggle_upload/docs/` before packaging. |
| `models/` | **No** large weights in git; real GGUFs attach as **Kaggle Models**. See `models/README.md`. |

Kaggle may expose mounts as **`/kaggle/input/<slug>/`** or **`/kaggle/input/datasets/<owner>/<slug>/`**. Patched notebooks resolve both; see `docs/kaggle_upload_manifest.md`.

## Core Kaggle notebook filesystem

These paths are the primary structure you will encounter inside Kaggle notebooks:

- **`/kaggle/input/` (read-only)**: attached datasets, competition bundles, and Kaggle Models.
  - Example dataset: `/kaggle/input/mimamori-bench-data/hybrid_social_arc_eval.csv`
  - Hub-style mounts may appear under: `/kaggle/input/datasets/<owner>/<dataset-slug>/...`
  - **Best practice**: never write here; discover mount names with `!ls /kaggle/input`.
- **`/kaggle/working/` (writable)**: notebook working directory and persisted “Output” artifacts.
  - **Best practice**: write exports (CSV, traces, reports) here.
- **`/kaggle/lib/` (environment-owned)**: Kaggle-provided helper utilities (when present).
  - **Best practice**: don’t write project code here; treat it as non-portable.

## Scripts (automation)

| Script | Role |
|--------|------|
| `patch_kaggle_notebooks.py` | Rewrites **`datasets/notebooks/*.ipynb`** + combined notebook: resolver, CSV paths, eval cell imports. |
| `push_kaggle_task_kernels.py` | `rsync` **`src/`** → `.kaggle_upload/runtime/src/`, copy **`docs/*.md`** + **`README.md`** → `.kaggle_upload/docs/`, copy task notebooks → hyphenated names, **`kaggle kernels push`**. |
| `validate_kaggle_bundle.py` | Checks CSV, notebook needles, upload `code_file` vs disk. |
| `build_kaggle_task_json.py` | Emits root `*.task.json` from `src/tasks/hybrid_social_arc.py`. |

## Removed / non-authoritative (do not resurrect)

- **`.kaggle_sync/`** — removed; duplicated task trees and confused the canonical path.
- **`.kaggle_upload/data/`** — removed; eval CSV is built from **`datasets/data/processed/`** only.
- **Duplicate markdown under `.kaggle_upload/docs/`** — removed; **push** repopulates from **`docs/`** + root **`README.md`**.

## Related

- `README.md` — overview and quickstart.  
- `docs/kaggle_upload_manifest.md` — attachment checklist and kernel slug notes.
