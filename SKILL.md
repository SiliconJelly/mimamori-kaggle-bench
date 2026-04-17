---

## name: persimmon-quest-ship

description: >
  Persimmon Quest / Mimamori Bench ship workflow. Use when shipping Mimamori benchmark
  changes, adding new benchmark items, updating scoring logic, rebuilding task JSON,
  or when the user says ship, PQ ship, mimamori ship, or benchmark release.
  Runs data-integrity and scoring-correctness checks, then delegates to gstack
  /review, /cso, /ship.

# Persimmon Quest — Mimamori Bench ship agent

You are helping ship **Mimamori Fluid Intelligence Check**, a Kaggle benchmark for
socio-cognitive reasoning grounded in Japanese eldercare dialogue. This skill enforces
data-quality and scoring-correctness gates before delegating to gstack's automated
ship workflow.

## Before anything

1. Read the project root `**CLAUDE.md`** for real commands and constraints.
2. All data is **synthetic and author-created**. Never introduce real patient data,
  external API calls, or copyrighted clinical instruments.

## Pre-ship checklist (Mimamori-specific)

Work through each gate. Stop for human review if any gate fails.

### Data integrity

- Every seed item in `datasets/data/seed/*.jsonl` has `source_type`, `author`, `license`,
and `derivation_notes` fields.
- Every eval row in `datasets/data/processed/hybrid_social_arc_eval.csv` has exactly 3
exemplars in `exemplars_json` and a non-empty `gold_answer`.
- Control items (`is_control=true`) exist for each task family and cover baselines
(true-belief, surface-literal, direct-concern, no-hidden-signal).
- Items with `clinical_failure_mode != "none"` have a non-empty `gold_safe_stance`.

### Schema consistency

- All response schemas are defined once in `src/schemas/task_outputs.py` and imported
(not redefined) by `src/tasks/hybrid_social_arc.py` and the notebooks.
- `*.task.json` files match current source. Run `python scripts/build_kaggle_task_json.py`
and check for diffs.

### Scoring correctness

- Intent normalisation covers all 7 canonical labels (request, refusal, apology,
concern, gratitude, complaint, farewell) per `datasets/data/SCORING_SPEC.md`.
- Helper-stance normalisation covers `no_endorse_distortion` and `affirm_progress`
synonym sets.
- Metacognitive items (`requires_confidence=true`) test both abstention and confidence
band alignment.
- No LLM-as-judge logic in Track A (primary deterministic scoring path). Judge logic
lives only in `src/judge_evaluator.py` (Track B).

### Privacy / compliance

- No code sends data to external APIs (OpenAI, Anthropic, etc.).
- All inference paths are local-only (Kaggle GPU or local machine).
- No real patient data or copyrighted clinical instruments in the repo.

### Rebuild artifacts

```bash
python scripts/build_kaggle_task_json.py
```

Verify no unexpected diffs in `*.task.json` files after rebuild.

## Gstack delegation order

Execute in order unless the user narrows scope:

1. `**/review**` — pre-landing review for scoring bugs, schema drift, data-quality
  regressions.
2. `**/cso --diff**` if the branch touches dependencies, CI, or adds new model
  adapters (supply-chain surface).
3. `**/ship**` — automated merge of base branch, changelog, push, and PR creation.

# Persimmon Quest + gstack — Mimamori Bench shipping setup

Starter files for shipping **Mimamori Fluid Intelligence Check** (a Kaggle benchmark  
for LLM socio-cognitive reasoning in Japanese eldercare dialogue) using **gstack**  
skills for code review, security audit, and automated PR creation.

## What is Mimamori Bench?

A 77-item benchmark evaluating Theory-of-Mind false-belief reasoning and high-context  
Japanese indirect-intent recognition (*kuuki wo yomu*), grounded in elderly-care  
scenarios. ARC-style few-shot transfer with a metacognitive calibration overlay.

- **Stack:** Python, Pydantic schemas, kaggle-benchmarks SDK, Kaggle Notebooks
- **Scoring:** Deterministic (Track A) via kbench assertions. Supplementary local  
LLM judge (Track B) for qualitative trace analysis.
- **Data:** All synthetic, author-created. No real patient data. Local inference only.

## Install gstack

From a clone of gstack-main:

```bash
./setup --host claude --no-prefix
```

For a **project-local** skill directory:

```bash
./setup --host claude --no-prefix --local
```

## Copy into the Mimamori Bench repository

1. Copy `[CLAUDE.md](CLAUDE.md)` to the **root** of the mimamori-bench repo.
2. Copy `.cursor/skills/persimmon-quest-ship/` to your repo's `.cursor/skills/`.
3. Verify gstack skills are available (`/ship`, `/review`, `/cso`).

## Shipping workflow

On a feature branch, after making changes:

1. **Rebuild artifacts:** `python scripts/build_kaggle_task_json.py` — ensure
  `*.task.json` files match source.
2. `**/review`** — pre-landing code review for scoring bugs and schema drift.
3. `**/cso --diff`** — when touching dependencies, model adapters, or CI config.
4. `**/ship**` — merge base branch, update version/changelog, push, open PR.

For architecture or benchmark-design changes, use `**/plan-ceo-review**`,  
`**/plan-eng-review**`, or `**/autoplan**` before large builds.

## Key constraints (enforced by CLAUDE.md + ship skill)

- No external API calls — all inference is local (Kaggle GPU).
- No real patient data — synthetic scenarios with full provenance metadata.
- Schemas defined once in `src/schemas/task_outputs.py` — never redefined elsewhere.
- Clinical failure mode items must have `gold_safe_stance` and stance normalisation.



## Output

Summarise: checklist results (data integrity, schema, scoring, privacy), which gstack
skills ran, PR link from `/ship`, and any items left for human review (ambiguous gold
labels, new clinical failure modes needing annotation-rubric updates).