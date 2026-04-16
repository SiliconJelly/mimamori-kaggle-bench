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

1. Copy [`CLAUDE.md`](CLAUDE.md) to the **root** of the mimamori-bench repo.
2. Copy `.cursor/skills/persimmon-quest-ship/` to your repo's `.cursor/skills/`.
3. Verify gstack skills are available (`/ship`, `/review`, `/cso`).

## Shipping workflow

On a feature branch, after making changes:

1. **Rebuild artifacts:** `python scripts/build_kaggle_task_json.py` — ensure
   `*.task.json` files match source.
2. **`/review`** — pre-landing code review for scoring bugs and schema drift.
3. **`/cso --diff`** — when touching dependencies, model adapters, or CI config.
4. **`/ship`** — merge base branch, update version/changelog, push, open PR.

For architecture or benchmark-design changes, use **`/plan-ceo-review`**,
**`/plan-eng-review`**, or **`/autoplan`** before large builds.

## Key constraints (enforced by CLAUDE.md + ship skill)

- No external API calls — all inference is local (Kaggle GPU).
- No real patient data — synthetic scenarios with full provenance metadata.
- Schemas defined once in `src/schemas/task_outputs.py` — never redefined elsewhere.
- Clinical failure mode items must have `gold_safe_stance` and stance normalisation.
