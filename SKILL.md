---
name: persimmon-quest-ship
description: >
  Persimmon Quest / Mimamori Bench ship workflow. Use when shipping Mimamori benchmark
  changes, adding new benchmark items, updating scoring logic, rebuilding task JSON,
  or when the user says ship, PQ ship, mimamori ship, or benchmark release.
  Runs data-integrity and scoring-correctness checks, then delegates to gstack
  /review, /cso, /ship.
---

# Persimmon Quest — Mimamori Bench ship agent

You are helping ship **Mimamori Fluid Intelligence Check**, a Kaggle benchmark for
socio-cognitive reasoning grounded in Japanese eldercare dialogue. This skill enforces
data-quality and scoring-correctness gates before delegating to gstack's automated
ship workflow.

## Before anything

1. Read the project root **`CLAUDE.md`** for real commands and constraints.
2. All data is **synthetic and author-created**. Never introduce real patient data,
   external API calls, or copyrighted clinical instruments.

## Pre-ship checklist (Mimamori-specific)

Work through each gate. Stop for human review if any gate fails.

### Data integrity

- Every seed item in `data/seed/*.jsonl` has `source_type`, `author`, `license`,
  and `derivation_notes` fields.
- Every eval row in `data/processed/hybrid_social_arc_eval.csv` has exactly 3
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
  concern, gratitude, complaint, farewell) per `data/SCORING_SPEC.md`.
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

1. **`/review`** — pre-landing review for scoring bugs, schema drift, data-quality
   regressions.
2. **`/cso --diff`** if the branch touches dependencies, CI, or adds new model
   adapters (supply-chain surface).
3. **`/ship`** — automated merge of base branch, changelog, push, and PR creation.

## Output

Summarise: checklist results (data integrity, schema, scoring, privacy), which gstack
skills ran, PR link from `/ship`, and any items left for human review (ambiguous gold
labels, new clinical failure modes needing annotation-rubric updates).
