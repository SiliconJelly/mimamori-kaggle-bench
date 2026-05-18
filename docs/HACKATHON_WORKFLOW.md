# Kaggle Hackathon Workflow

## 5-6 Hour Build Path

1. Rebuild assets:
   ```bash
   python3 scripts/build_neurobench_assets.py
   ```
2. Validate corpus, task references, provenance, notebook, and export folder:
   ```bash
   python3 scripts/validate_neurobench.py
   ```
3. Run the smoke leaderboard:
   ```bash
   python3 scripts/run_smoke_benchmark.py
   ```
4. Test the chatbot demo:
   ```bash
   python3 app/neurochat_cli.py --session session_002 --question "Should the BCI execute this command?"
   ```
5. Upload `kaggle_packages/neurobench-gemma-bci-eeg-rag-dataset/` to Kaggle as a Dataset.
6. Create a Kaggle Notebook from `notebooks/neurobench_gemma_kaggle_demo.ipynb`.
7. Attach Gemma/MedGemma model assets where available.
8. Replace smoke outputs with real model output rows and rerun scoring.

## Kaggle Dataset Push

Run this from the generated dataset export folder:

```bash
cd kaggle_packages/neurobench-gemma-bci-eeg-rag-dataset
kaggle datasets create -p .
```

Or use the repo-root non-interactive path:

```bash
export KAGGLE_USERNAME=tanjimmohamednirjhor
export KAGGLE_API_TOKEN=...
python3 generate_data.py
./deploy_dataset.sh
```

If the dataset already exists, use:

```bash
kaggle datasets version -p . -m "Update NeuroBench-Gemma RAG dataset"
```

## Raw EEG Packages

Dataset 01 has been split into its own package:

```bash
cd kaggle_packages/japaneeg-ds007591-raw-eeg-emg-mini
kaggle datasets create -p . --dir-mode zip
```

Dataset 02 is fetch-first and package-second. Do not upload the source repo clone or `.venv`; package only after a real EDF run exists:

```bash
scripts/fetch_japaneeg_openvocab_subset.sh
python3 scripts/package_japaneeg_openvocab_for_kaggle.py
```

## Submission Emphasis

- Health and sciences impact: safer EEG/BCI assistant evaluation.
- Technical depth: deterministic benchmark, offline RAG, structured outputs, safety scoring.
- Story: LLMs should not decode raw EEG; they should explain, validate, retrieve evidence, and adapt the interface safely.
