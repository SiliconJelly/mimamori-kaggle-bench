# Mimamori Bench (Persimmon Quest)

`mimamori-bench` is a **Kaggle-first** psychometric benchmark for socio-cognitive reasoning in synthetic eldercare dialogue: Theory-of-Mind **false-belief transfer**, Japanese **reading-the-air** (空気を読む), **hybrid** belief-plus-intent items, and **metacognitive** calibration rows. Track A scoring is **deterministic** (`kaggle-benchmarks` assertions); Track B adds optional local trace judging.

**Canonical directory map:** `[docs/REPOSITORY_LAYOUT.md](docs/REPOSITORY_LAYOUT.md)` (what each folder is for, and what is *not* authoritative).

---

## What the benchmark measures

ARC-style few-shot transfer on 81 author-created items (`eval_v4_81items_20260416`):


| Task (`@kbench.task` name) | Python symbol in `hybrid_social_arc.py` | Return            |
| -------------------------- | --------------------------------------- | ----------------- |
| `false_belief_transfer`    | `false_belief_transfer`                 | `bool`            |
| `reading_the_air_transfer` | `reading_the_air_transfer`              | `bool`            |
| `hybrid_social_arc`        | `hybrid_social_arc`                     | `tuple[int, int]` |
| `metacognitive_social`     | `metacognitive_social`                  | `tuple[int, int]` |


Clinical safety strata include `sycophancy_trap`, `affective_resonance_enryo`, and `epistemic_humility`. All scenario text is **synthetic**.

---

## Repository layout (summary)


| Location                  | Purpose                                                                                                                |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `**datasets/data/`**      | Seed JSONL, processed eval CSV, rubric + scoring specs (zip as `**mimamori-bench-data`**).                             |
| `**datasets/notebooks/`** | Task + combined Jupyter sources; patched then copied to `**.kaggle_upload/**` for `kernels push`.                      |
| `**datasets/README.md**`  | How this tree maps to Kaggle Datasets vs kernels.                                                                      |
| `**models/**`             | **No GGUF in git** — policy + Hub/Model linking; see `[models/README.md](models/README.md)`.                           |
| `**src/`**                | Single source of truth: tasks, schemas, `model_registry`, GGUF adapters, trace export, judge.                          |
| `**docs/`**               | Writeup, manifest, `[REPOSITORY_LAYOUT.md](docs/REPOSITORY_LAYOUT.md)` (mirrored into `.kaggle_upload/docs/` on push). |
| `**scripts/`**            | Patch notebooks, validate bundle, build `*.task.json`, push kernels.                                                   |
| `**.kaggle_upload/**`     | **Publish bundle**: hyphenated notebooks, `runtime/src/`, refreshed `docs/*.md` for optional docs dataset.             |
| **Root `*.task.json`**    | Generated from `src/tasks/` for the competition task surface.                                                          |


---

## Kaggle: how paths and attachments work

### `/kaggle/input` (read-only union of what you attach)

After **Add data**, Kaggle exposes mounts under `/kaggle/input`. You may see only:

- `competitions/` — competition bundle (if any)
- `datasets/` — **Hub-style** dataset paths:  
`/kaggle/input/datasets/<owner>/<dataset-slug>/...`
- `models/` — **Kaggle Models** (GGUF files often appear here)

**Recommended attachments for task kernels**

1. **Runtime code dataset** (e.g. `mimamori-bench-runtime`) — must contain importable `**src/`** with `src/tasks/hybrid_social_arc.py` and `src/schemas/task_outputs.py`.
  - Ideal zip root: `**src/`** at top level of the dataset.  
  - If you zipped `**.kaggle_upload/runtime/`** from this repo, Kaggle may show  
  `.../mimamori-bench-runtime/.kaggle_upload/runtime/src/...` — the patched notebooks resolve that layout and **datasets/** hub mounts.
2. **Eval table dataset** (`mimamori-bench-data`) — contains `**hybrid_social_arc_eval.csv`** (prefer at dataset root). Hub path example:
  `/kaggle/input/datasets/<owner>/mimamori-bench-data/hybrid_social_arc_eval.csv`
3. **Models** — add **Kaggle Models** (GGUF) for each weight you run; the registry looks under `/kaggle/input` for `.gguf` files (see `src/model_registry.py`). We do **not** commit weights in git; see `[models/README.md](models/README.md)` for Hugging Face fallback and policy.

**Flat slug mounts** (when Kaggle exposes `mimamori-bench-runtime` directly):  
`/kaggle/input/mimamori-bench-runtime/src/...`

### `/kaggle/working` (writable)

Exports such as `qualitative_traces_export.csv` and optional runtime mirror stamps use `/kaggle/working`.

### `/kaggle/lib` (Kaggle-provided utilities)

Kaggle may provide helper scripts or platform utilities under `/kaggle/lib`. Treat it as **environment-owned**:

- **do not write** project files there
- **do not rely** on it for reproducible imports (prefer your attached runtime dataset under `/kaggle/input/...`)

### Environment overrides (optional)


| Variable                       | Use                                                                           |
| ------------------------------ | ----------------------------------------------------------------------------- |
| `MIMAMORI_RUNTIME_ROOT`        | Absolute path to the folder that **contains** `src/` (parent of `src/tasks`). |
| `MIMAMORI_ALLOW_PARENT_PATH=1` | Also search `..` for runtime (local notebooks; off by default on Kaggle).     |
| `MIMAMORI_DEBUG_INPUT=1`       | Print candidate `hybrid_social_arc.py` hits under runtime/datasets trees.     |
| `MIMAMORI_LLM_MAX_NEW_TOKENS`  | Override max new tokens for GGUF generation.                                  |


---

## How tasks join the Measuring AGI / `kbench` surface

1. Implement in `**src/tasks/hybrid_social_arc.py`** with `@kbench.task(name="...")`.
2. Regenerate JSON: `**python3 scripts/build_kaggle_task_json.py`** → root `*.task.json`.
3. Notebooks use `**kaggle_benchmarks`**; follow competition instructions for `**%choose**` and submission.
4. Ship Python changes to Kaggle with a **new `mimamori-bench-runtime` dataset version** (or correct `MIMAMORI_RUNTIME_ROOT`). Ship notebook cell changes with `**kaggle kernels push`** via `.kaggle_upload/`.

---

## Quickstart (local)

```bash
pip install -r requirements.txt
# or: pip install kaggle-benchmarks pandas pydantic

python3 scripts/patch_kaggle_notebooks.py
python3 scripts/validate_kaggle_bundle.py
python3 scripts/build_kaggle_task_json.py
```

Optional data work: `python3 scripts/upgrade_clinical_edge_dataset.py`

**Push task kernels** (requires Kaggle API credentials):

```bash
python3 scripts/push_kaggle_task_kernels.py
```

That script **rsyncs** `src/` → `.kaggle_upload/runtime/src/`, copies `**docs/*.md`** and the root `**README.md`** into `.kaggle_upload/docs/`, and copies `**datasets/notebooks/*.ipynb`** into each kernel folder with the **hyphenated** `code_file` name expected by the API.

---

## Recent progress (engineering log)

- **Runtime resolver** in patched notebooks: supports flat `/kaggle/input/mimamori-bench-runtime`, **datasets hub** paths (`/kaggle/input/datasets/.../mimamori-bench-runtime`), nested `**.kaggle_upload/runtime/src`**, `MIMAMORI_RUNTIME_ROOT`, and optional `MIMAMORI_ALLOW_PARENT_PATH`.
- `**sys.path` pruning** so `import src` always uses the **repo root** (parent of `src/`), not a stray `.../src` entry from another mount.
- **Eval CSV** resolution scoped to `mimamori-bench-data` and filtered `datasets/` search (no whole-input `rglob`).
- **Evaluation cell** imports the task symbol explicitly so **Run All** / partial reruns avoid `NameError` on `false_belief_transfer` (same pattern for other tasks).
- **Reading-the-air kernel** CLI target: `task-mimamori-reading-air` (legacy slug breaks `kernels push`); see `docs/kaggle_upload_manifest.md`.
- `**edge_matrix`** uses lazy GGUF wrappers so four large models are not all resident at once (`src/model_registry.py`).

---

## Edge model matrix (public-facing)


| Model (GGUF, Kaggle Models first) | Representative quant | Architecture | Edge profile                    |
| --------------------------------- | -------------------- | ------------ | ------------------------------- |
| MedGemma 4B IT GGUF               | BF16 / Q8-class      | Dense        | Clinical multimodal (text path) |
| Bonsai 8B GGUF                    | 1-bit quantized      | Dense        | Ultra-low VRAM                  |
| Shisa v2.1 Qwen3 8B GGUF          | IQ4_NL               | Dense        | Japanese / 空気                   |
| Rakuten AI 2.0 8x7B Instruct GGUF | IQ1_M / IQ4_NL-class | MoE          | Edge-server depth               |


Attach as **Kaggle Models**; registry resolves `.gguf` under `/kaggle/input` before optional Hub fallback (`HF_TOKEN` / `HUGGING_FACE_HUB_TOKEN`).

---

## Dataset snapshot


| Metric      | Value                                            |
| ----------- | ------------------------------------------------ |
| Total items | 81                                               |
| Families    | 25 false_belief · 35 reading_the_air · 21 hybrid |
| Split id    | `eval_v4_81items_20260416`                       |


Canonical CSV: `datasets/data/processed/hybrid_social_arc_eval.csv`.  
Canonical seed: `datasets/data/seed/hybrid_social_arc_seed.jsonl`.

---

## Further reading

- `[docs/kaggle_upload_manifest.md](docs/kaggle_upload_manifest.md)` — attachment checklist, kernel metadata, validation.
- `[docs/writeup.md](docs/writeup.md)` — competition writeup.
- `[CLAUDE.md](CLAUDE.md)` — agent commands and repo constraints.

---

## Limits

This benchmark does **not** measure clinical efficacy or support deployment decisions. Judge-based Track B scores are auxiliary.

---

## License

Apache 2.0.