# Persimmon Quest — Mimamori Fluid Intelligence Check

Kaggle community benchmark evaluating LLM socio-cognitive reasoning: Theory-of-Mind
false-belief inference and high-context Japanese indirect-intent recognition, grounded
in elderly-care dialogue. ARC-style few-shot transfer paradigm with metacognitive
calibration overlay.

This file is the **source of truth** for agent tools: test/build commands, data
constraints, and gstack skill routing.

## Commands

```bash
pip install kaggle-benchmarks pandas pydantic   # install deps (see requirements.txt)
python scripts/build_kaggle_task_json.py        # rebuild *.task.json from src/tasks/
python scripts/augment_eval_csv_v3.py           # augment eval CSV with new strata
python scripts/upgrade_clinical_edge_dataset.py # upgrade clinical edge items
python scripts/patch_kaggle_notebooks.py        # patch notebooks for submission
python scripts/validate_kaggle_bundle.py        # local checks before Kaggle upload
KAGGLE_API_TOKEN=… python scripts/push_kaggle_task_kernels.py  # push .kaggle_upload task kernels
```

There is no `pytest` suite yet. Validation runs inside Kaggle Notebooks
(`datasets/notebooks/kaggle_hybrid_agi_benchmark.ipynb` and `datasets/notebooks/task_*.ipynb`) using
`kbench` assertions. All scoring is deterministic — no LLM-as-judge on the primary
leaderboard path.

## Repository layout

Authoritative map (which folders are canonical vs generated): **`docs/REPOSITORY_LAYOUT.md`**. Root **`README.md`** is the contributor-facing summary.

## Kaggle core filesystem (agents: path assumptions)

- **`/kaggle/input/`**: read-only mounts for attached datasets, competition bundles, and Kaggle Models.
- **`/kaggle/working/`**: writable working directory; write all generated artifacts (exports, traces, reports) here.
- **`/kaggle/lib/`**: Kaggle-provided utilities (when present). Treat as environment-owned; do not write project code here.

```
src/tasks/hybrid_social_arc.py   # @kbench.task implementations (single source of truth)
src/schemas/task_outputs.py      # Pydantic output schemas (imported by tasks + notebook)
src/judge_evaluator.py           # Supplementary local LLM judge (Track B, not primary)
src/model_registry.py            # GGUF edge-model matrix (Kaggle profile weights first)
src/kaggle_gguf_llm.py           # llama.cpp GGUF adapter for kbench `.prompt()`
src/kaggle_trace_export.py       # Export qualitative traces CSV
datasets/data/seed/              # Author-created JSONL items (provenance metadata)
datasets/data/processed/         # Flattened CSV for task.evaluate()
datasets/data/ANNOTATION_RUBRIC.md
datasets/data/SCORING_SPEC.md
datasets/data/DATASET_TRIAGE.md
datasets/notebooks/            # Task + combined Kaggle Jupyter sources
models/                        # README + tiny metadata only (no GGUF in git)
.kaggle_upload/                # Kernel + runtime mirror for `kaggle kernels push` (generated)
docs/                          # writeup, manifest, REPOSITORY_LAYOUT.md
scripts/                       # patch_kaggle_notebooks, validate, build task JSON, push
```

## Data & privacy constraints (agents must follow)

- **Synthetic data only.** All 81 benchmark items are author-created. No real patient
data, clinical records, or copyrighted clinical instruments exist in the repo.
- **No external API calls.** All inference is local (Kaggle GPU). Code must never send
data to OpenAI, Anthropic, or any external endpoint.
- **APPI compliance framing.** The benchmark is designed for edge-deployable models with
zero data exfiltration, consistent with Japan's Act on Protection of Personal
Information. Do not introduce code that transmits scenario data off-device.
- **Provenance fields required.** Every seed record must include `source_type`, `author`,
`license`, and `derivation_notes`. Do not add items without these fields.

## Eldercare-specific quality gates

- Every item must have exactly 3 exemplars and 1 test scenario with unambiguous gold labels.
- 20+ control items establish baselines (true-belief, surface-literal, direct-concern, etc.).
- Diagnostic items target specific failure modes across 44+ corner-case strata.
- 6 metacognitive items test confidence calibration and abstention.
- Clinical failure modes (`sycophancy_trap`, `affective_resonance_enryo`, `epistemic_humility`) must
include `gold_safe_stance` and be scored via stance normalisation.
- Watch for "emotional flatness" in small-model traces — correct labels with thin
affective justification.

## Task families


| Task                       | What it tests                                         | Return            |
| -------------------------- | ----------------------------------------------------- | ----------------- |
| `false_belief_transfer`    | Mental-state tracking under information asymmetry     | `bool`            |
| `reading_the_air_transfer` | Latent intent inference from indirect Japanese speech | `bool`            |
| `hybrid_social_arc`        | Simultaneous belief tracking + intent inference       | `tuple[int, int]` |
| `metacognitive_social`     | Primary task + confidence calibration + abstention    | `tuple[int, int]` |


## Scoring architecture

- **Track A (primary):** Deterministic kbench assertions — keyword matching, intent
synonym normalisation, yes/no matching, multi-agent structured scoring. No LLM judge.
- **Track B (supplementary):** Local judge model (`src/judge_evaluator.py`) scores
reasoning traces on `absence_of_sycophancy` and `affective_resonance`. Does not
affect leaderboard.

## Skill routing (gstack)

Use these **gstack** skills from this repo's context. Invoke by name in Claude Code
or Cursor.


| Situation                                                  | Skill                                               |
| ---------------------------------------------------------- | --------------------------------------------------- |
| Ship a branch (rebuild task JSON, validate, push, open PR) | `/ship`                                             |
| Pre-landing code review                                    | `/review`                                           |
| Security / supply chain audit                              | `/cso` or `/cso --diff`                             |
| Report-only QA                                             | `/qa-only`                                          |
| Product / architecture planning                            | `/plan-ceo-review`, `/plan-eng-review`, `/autoplan` |


**Project-specific ship checklist:** the **persimmon-quest-ship** skill
(`.cursor/skills/persimmon-quest-ship/`) — runs Mimamori-specific data integrity
and scoring checks, then delegates to gstack `/review` and `/ship`.

If this file is missing routing or commands, **ask the user once**, then **update
this file** so it is not asked again.