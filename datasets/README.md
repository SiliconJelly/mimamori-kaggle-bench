# `datasets/` — repository mirror of what you attach on Kaggle

This directory groups **everything that ships as Kaggle Datasets** (tabular + narrative data) and the **Jupyter notebooks** that consume those datasets alongside `src/`.

It is **not** the same path as Kaggle’s `/kaggle/input/datasets/` hub folder; the name reflects the *role* of the content (benchmark data + data notebooks).

## Layout

| Path | Kaggle expectation |
|------|--------------------|
| **`datasets/data/`** | Zip as **`mimamori-bench-data`** (or equivalent): include `processed/hybrid_social_arc_eval.csv` at the path your notebook resolver expects (typically dataset root or one nested folder). Also holds `seed/*.jsonl` and rubric/scoring markdown for provenance and judges. |
| **`datasets/notebooks/`** | Authoring copies of **task** and **combined** notebooks. These files are **not** uploaded as a dataset; they are copied into **`.kaggle_upload/notebooks/`** and pushed as **Kernels**. They *read* from `/kaggle/input/...` at run time. |

## Kaggle mapping (mental model)

| Kaggle mount | Typical repo source |
|--------------|---------------------|
| `mimamori-bench-runtime` | Zip of **`.kaggle_upload/runtime/`** (mirrors `src/` after `push_kaggle_task_kernels.py`) or a flat `src/` tree. |
| `mimamori-bench-data` | Zip contents of **`datasets/data/`** (at minimum the processed CSV). |
| Kaggle **Models** (GGUF) | Not stored in git; see **`models/README.md`**. |

See **`docs/kaggle_upload_manifest.md`** and **`docs/REPOSITORY_LAYOUT.md`** for the full checklist.
