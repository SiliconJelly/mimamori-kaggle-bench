# Mimamori Fluid Intelligence Check

A Kaggle community benchmark that evaluates whether large language models can
**generalise** socio-cognitive reasoning — specifically Theory-of-Mind false-belief
inference and high-context Japanese indirect-intent recognition — in an
ARC-style few-shot transfer paradigm, with a metacognitive calibration overlay.

## Why this matters

Current AGI benchmarks overwhelmingly test knowledge retrieval or formal
logic.  Real-world cognitive ability also requires understanding *what other
people believe, feel, and intend* — especially when those signals are implicit.
This benchmark isolates that capability in a culturally grounded setting and
adds a metacognitive dimension: does the model know when it is guessing?

## Key numbers

| Metric | Value |
|---|---|
| Total items | 70 |
| Task families | 4 (false_belief, reading_the_air, hybrid, metacognitive_social) |
| Control items | 18 |
| Diagnostic items | 27 |
| Metacognitive overlay items | 5 |
| Corner-case strata | 44 |
| Dataset version | `eval_v2_70items_20260401` |

## Repository layout

```
notebooks/              Kaggle-ready evaluation notebook
src/tasks/              @kbench.task implementations (single source of truth)
src/schemas/            Pydantic output schemas (canonical, imported by tasks + notebook)
data/seed/              Author-created JSONL items (provenance metadata)
data/processed/         Flattened CSV for task.evaluate()
data/ANNOTATION_RUBRIC.md  Annotation guidelines, ambiguity policy, versioning
data/SCORING_SPEC.md    Scoring specification and normalisation rules
data/DATASET_TRIAGE.md  External dataset classification (inspiration vs disallowed)
docs/writeup.md         Competition writeup
```

## Quickstart (local drafting)

```bash
pip install kaggle-benchmarks pandas pydantic
# then open notebooks/kaggle_hybrid_agi_benchmark.ipynb
```

## What's new in v2

- **15 new benchmark items** across 6 novel failure-mode strata: narrator-knowledge leakage, omission-as-signal, chronology reconstruction, second-order pragmatics, adversarial emotional bait, and no-hidden-signal controls
- **5 metacognitive overlay items** testing confidence calibration and abstention
- **Reconciled architecture**: schemas defined once in `src/schemas/`, imported by tasks and notebook
- **Multi-agent structured matching**: dedicated Pydantic schema for multi-agent belief tracking
- **External dataset triage**: classification of 30+ datasets as inspiration-only or disallowed

## Reproducibility

All benchmark items are author-created with explicit provenance.  Every seed
record includes `source_type`, `author`, `license`, and `derivation_notes`
fields.  See `data/seed/` for the canonical dataset and `data/ANNOTATION_RUBRIC.md`
for the full annotation and quality policy.

## License

This repository is released under the Apache 2.0 License for open research
reproducibility.
