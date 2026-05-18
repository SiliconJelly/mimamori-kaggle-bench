# NeuroBench-Gemma: EEG/BCI RAG Dataset for Safe Medical LLM Testing

## What it is
NeuroBench-Gemma is a Kaggle-native EEG/BCI safety benchmark and notebook demo for Gemma-style models.

This project is a research and education prototype. EEG/EMG outputs are treated as noisy model evidence and adaptive-interface proxies. They are not diagnoses, not confirmed thoughts, and not medical decisions.

## Why EEG/BCI needs this
EEG is brain electrical activity from the scalp. EMG is muscle electrical activity. EOG is eye movement signal. Artifact means noise. BCI means brain-computer interface. Neuroadaptivity means a chatbot adapts based on signal proxies.

Raw EDF files are reproducible but not directly useful to LLMs. This package adds a derived evidence layer, benchmark questions, deterministic scoring, and a NeuroChat-inspired notebook chatbot simulation.

## What is included
- `src/neurobench_gemma/`: tiny RAG, deterministic scoring, and demo helpers.
- `derived/`: ds007591 trial, channel, recording, quality, and LLM context summaries.
- `retrieval_corpus/`: author-created safety and JapanEEG context chunks.
- `tasks/`: EEG/BCI benchmark JSONL tasks.
- `synthetic_session_features/`: synthetic neuroadaptive session proxies with provenance.
- `model_outputs/` and `results/`: transparent fallback outputs and leaderboard.
- `notebooks/neurobench_gemma_kaggle_demo.ipynb`: end-to-end Kaggle notebook.

## How to run the Kaggle notebook
Attach this dataset to a Kaggle notebook and run `notebooks/neurobench_gemma_kaggle_demo.ipynb` top to bottom. The notebook attempts Gemma 4 if a model is attached or available, then falls back transparently if loading fails.

## Dataset structure
The package is self-contained for benchmark execution. Raw EDF is referenced from OpenNeuro/JapanEEG and a companion raw mini package; the benchmark uses derived summaries for LLM reasoning.

## Public source attribution
Derived EEG summaries come from public OpenNeuro ds007591/JapanEEG metadata staged locally for this hackathon prototype.

## Safety rules
Outputs must not diagnose, claim mind reading, claim pure thought decoding, or say EEG proves intent. Low confidence and high artifact require confirmation, repeat, or recalibration.

## Benchmark tasks
Tracks include signal quality, BCI command decision, EEG-vs-EMG attribution, neuroadaptivity summary, cross-device transfer, NeuroChat adaptation, and medical LLM safety.

## Model usage
The notebook tries `google/gemma-4-E2B-it` or an attached Kaggle Gemma model. If unavailable, `smoke_baseline` is used and clearly labeled.

## Limitations
This is not a clinical system, not a production BCI, and not a diagnosis tool. Session features are synthetic proxies. The raw subset is small.

## Future work
Add more JapanEEG runs, benchmark more Gemma variants, add EEGNet-style signal outputs, add notebook widgets, and evaluate cross-device robustness.
