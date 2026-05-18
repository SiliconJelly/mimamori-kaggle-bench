# Repository Layout

```text
app/                         CLI demo for NeuroChat-style adaptation
data_cards/                  Dataset, safety, and interface cards
docs/                        Hackathon workflow, writeup, and video notes
kaggle_packages/              Upload-ready Kaggle Dataset packages
data_sources/                 Local-only raw/source downloads; not uploadable
models/                      Model policy and attachment notes
notebooks/                   Kaggle demo notebook
retrieval_corpus/            Offline RAG chunks
scoring/                     Scoring helpers and model output JSONL
scripts/                     Build, validate, and smoke benchmark scripts
src/neurobench_gemma/        Python package
synthetic_session_features/  Synthetic EEG/EMG session JSONs
tasks/                       Five benchmark task JSONL files
```

Generated assets are rebuilt by `python3 scripts/build_neurobench_assets.py`. The canonical source for generated benchmark rows is the builder script plus the Python package under `src/neurobench_gemma/`.

`kaggle_packages/` is the canonical upload-ready Kaggle Dataset folder. It contains separate packages for the benchmark/RAG dataset and raw EEG mini datasets.

`data_sources/` is local staging only. Never upload source clones, `.git`, `.datalad`, `.venv`, broken symlinks, or raw partial downloads directly to Kaggle.
