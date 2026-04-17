# `models/` — how weights are supplied (nothing large is committed here)

This repository **does not** store GGUF weights or full model checkpoints in git. Hackathon runs use **Kaggle-native** model delivery plus optional **Hugging Face Hub** fallback, consistent with local-only inference on the notebook GPU.

## What lives in this folder

| Path | Purpose |
|------|---------|
| **`models/shisa_model_bundle/dataset-metadata.json`** | Example **Kaggle Dataset** metadata only (no weights). Used when packaging a thin “model pointer” dataset, not the full Shisa GGUF. |
| **`models/README.md`** | This file. |

## How models are linked for the hackathon

1. **Kaggle Models (preferred on Kaggle)**  
   Add **Models** from the notebook **Add data** UI. Files appear under `/kaggle/input/` (often under a `models/` segment in the union mount).  
   `src/model_registry.py` walks `/kaggle/input` for `*.gguf` paths that match each registry entry’s hints.

2. **Hugging Face Hub (fallback)**  
   If no local file is found, the GGUF loader can fetch pinned **`gguf_hf_repo_id`** + **`gguf_hf_filename`** via `llama-cpp-python` / Hub APIs, using **`HF_TOKEN`** or **`HUGGING_FACE_HUB_TOKEN`** from Kaggle User Secrets when needed.

3. **No “model image” in-repo**  
   We do **not** vendor multi-gigabyte binaries in GitHub. Reproducibility comes from **pinned filenames and repos** in `model_registry.py` plus documented Kaggle Model attachments.

For the four-edge public matrix (MedGemma, Bonsai, Shisa, Rakuten 8×7B), see the **Edge Model Matrix** section in the root **`README.md`**.
