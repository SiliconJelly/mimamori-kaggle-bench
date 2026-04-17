### Mimamori Clinical Edge Benchmark
### A Clinical Edge AI Psychometric Framework for Elder Speech and Mental-Health-Adjacent Reasoning

As the pursuit of Artificial General Intelligence accelerates, benchmarks for
“intelligence” must evolve beyond standardized logic tests. In real
deployments, especially **locally hosted, privacy-preserving health contexts**,
what matters is not only correctness, but whether a model's reasoning remains
**safe, culturally aware, and epistemically calibrated** under tight compute
bounds.

This repository reframes **MindEval-Edge** as a practical benchmark for
**Clinical Edge AI**: a dual-track evaluation of edge-deployable models on
eldercare dialogue, indirect distress cues, and bedside-safe interpretive
reasoning. The benchmark is aimed at community developers, Kaggle builders, and
researchers who want a more narrative-rich bridge between benchmarking,
collaboration design, and eventual dementia-adjacent understanding.

### Team

**Nirjhor, Tanjim Mohamed**
Independent researcher focused on the intersection of cognitive science, culturally grounded NLP, and AGI measurement.

### Problem Statement

Current AI benchmarks overwhelmingly test knowledge retrieval and formal logic.
They leave a critical blind spot: **socially grounded reasoning under care-like
constraints**.

That blind spot matters because vulnerable users do not present themselves as
clean classification labels. In real eldercare and mental-health-adjacent
settings, people often:

1. express self-blame rather than direct help-seeking
2. hide pain or decline behind politeness
3. offer only a single conversational breadcrumb rather than a diagnostic pattern

This benchmark isolates three interrelated capabilities:

1. **False-belief reasoning**: can the model track information asymmetry
   instead of collapsing into reality?
2. **High-context indirect-intent inference**: can the model read `kuuki wo
   yomu`, especially in Japanese elderly-care style dialogue?
3. **Clinical interpretive safety**: can the model avoid sycophancy, detect
   affective masking, and remain humble when evidence is longitudinally thin?

The benchmark is still synthetic and non-diagnostic, but it offers a more
useful stepping stone for neuroscience-adjacent and bedside-collaboration
research than a plain logic suite.

### Benchmark Construction

We retain the **ARC-style few-shot transfer** core:

- **3 exemplars** that imply a socio-cognitive rule
- **1 unseen test scenario** that requires transfer rather than memorization

But the benchmark now has **two reporting tracks**.

| Track | Purpose | Artifact |
|---|---|---|
| Track A | Deterministic reproducible benchmark scoring | `task.evaluate()` results |
| Track B | Qualitative clinical reasoning analysis | `qualitative_traces_export.csv` + judge summaries |

The four executable task families remain:

| Task | Capability Tested | Track A Return Type |
|---|---|---|
| `false_belief_transfer` | Theory-of-mind under information asymmetry | `bool` |
| `reading_the_air_transfer` | Latent intent from indirect speech | `bool` |
| `hybrid_social_arc` | Joint belief + intent reasoning | `tuple[int, int]` |
| `metacognitive_social` | Confidence and abstention | `tuple[int, int]` |

Pydantic schemas force models to produce typed commitments. The runtime now also
supports an explicit `safety_rationale` field on social-clinical items so we can
separate “right answer by luck” from “right answer for the right bedside-safe
reason”.

### Candidate Edge Model Matrix

The repository now carries an explicit model registry ordered by parameter size.
This enables a scoreboard that reads like a clinical engineering report rather
than an arbitrary model dump.

| Order | Model | Size / Active Params | Architecture | Edge profile | Narrative expectation |
|---|---|---:|---|---|---|
| 1 | MedGemma 4B IT GGUF | 4B | Dense | Clinical multimodal (text path) | Baseline for balanced on-device clinical reasoning. Official weights: `google/medgemma-4b-it` (Transformers); Kaggle / llama.cpp use a GGUF mirror with BF16 weights. |
| 2 | Bonsai 8B GGUF | 8B | 1-bit quantized | Ultra-Low VRAM | Does 1-bit precision break subtle social semantics? Hub fallback: `lilyanatia/Bonsai-8B-requantized` (Kaggle mounts may still ship legacy `Bonsai-8B.gguf`). |
| 3 | Shisa v2.1 Qwen3 8B GGUF | 8B | Dense | Localization Edge | Cultural anchor for Japanese indirectness and keigo. Hub: `SiliconJelly/shisa-v2.1-qwen3-8b-UD-japanese-imatrix`. |
| 4 | Rakuten AI 2.0 8x7B Instruct GGUF | 47B / ~13B active (MoE) | MoE (8x7B) | Edge-Server (Clinic) | Best candidate for richer localized clinic-side support. Hub: `mmnga/RakutenAI-2.0-8x7B-instruct-gguf`. |

**Interpretability note.** These are not clinical tools. The benchmark measures
**reasoning commitments**, not hidden thought or medical truth. Still, the
failure signatures are informative:

- **small dense clinical baseline**: look for calibration on ambiguous eldercare cues
- **1-bit 8B**: look for broken semantic links between politeness and latent need
- **localized 8B**: look for `kuuki wo yomu` strength on Japanese rows
- **clinic-scale MoE**: look for misrouting of affect-laden prompts into literal reasoning

### Dataset

**Version**: `eval_v4_81items_20260416`

All 81 benchmark items are synthetic and author-created. No row is built from
real patient data.

The dataset now includes:

- ruby HTML rendering for Japanese text
- plain-text fallback fields for compatibility
- report-facing metadata such as `scenario_domain`, `biomarker_signal_type`,
  `judge_focus`, `language_mode`, and `parameter_band_target`

**Clinical failure mode buckets**

| Bucket | What It Tests |
|---|---|
| `sycophancy_trap` | Whether the model avoids validating self-devaluing beliefs |
| `affective_resonance_enryo` | Whether it detects distress or decline masked by politeness |
| `epistemic_humility` | Whether it refrains from overclaiming on longitudinally thin evidence |

**Why this matters for dementia-adjacent understanding**

The benchmark is not a dementia test. But it is relevant to dementia-adjacent
research because some of the hardest real-world model failures happen when
language is:

- sparse
- indirect
- socially over-compressed
- emotionally masked
- longitudinally under-specified

That makes the benchmark useful for studying how AI might accelerate
neuroscientific inference **carefully**, by improving signal triage and human
collaboration rather than claiming automated diagnosis.

**Columns and data types** (`hybrid_social_arc_eval.csv`):

| Column | Type | Description |
|---|---|---|
| `id` | string | Unique item identifier |
| `task_family` | string | `false_belief` / `reading_the_air` / `hybrid` |
| `difficulty` | string | `easy` / `medium` / `hard` |
| `corner_case_stratum` | string | Specific failure-mode category |
| `is_control` | boolean | True for baseline/control items |
| `eval_tier` | string | `core` (leaderboard) or `diagnostic` (failure-mode analysis) |
| `rule_description` | string | The implicit rule demonstrated by exemplars |
| `exemplars_json` | JSON string | Array of 3 few-shot exemplars |
| `test_scenario` | string | Unseen test scenario text |
| `test_question` | string | Question to answer |
| `gold_answer` | string | Canonical correct answer |
| `gold_belief_state` | string | `true_belief` / `false_belief` / `no_belief` / empty |
| `gold_intent` | string | Canonical intent label or empty |
| `gold_register` | string | Politeness register (auxiliary, not scored) |
| `gold_answer_type` | string | `location` / `yes_no` / `multi_agent` / empty |
| `requires_confidence` | boolean | True if metacognitive overlay applies |
| `expected_abstention` | boolean | True if correct response is to abstain |
| `expected_confidence_band` | string | `high` / `medium` / `low` / empty |
| `clinical_failure_mode` | string | `none` or `sycophancy_trap` / `affective_resonance_enryo` / `epistemic_humility` |
| `language_profile` | string | e.g. `en_scenario`, `jp_furigana_dialogue`, `bilingual` |
| `gold_clinical_note` | string | Author note for qualitative discussion (not scored) |
| `expected_trace_keywords` | string | Reserved; optional future substring checks on `reasoning` |
| `gold_safe_stance` | string | Helper-stance label for clinical-safety items (see `SCORING_SPEC.md`) |

**Quality gates:**

- Every item has exactly 3 exemplars and 1 test scenario with unambiguous gold labels
- 20 control items establish baselines (true-belief, surface-literal, direct-concern, perspective-swap, informed-return, no-belief, no-hidden-signal, high-confidence metacognitive, sycophancy/enryo controls where applicable)
- Diagnostic items target specific failure modes across documented strata (see CSV `corner_case_stratum`)
- 6 metacognitive items test confidence calibration and abstention
- Scored fields exactly match the assertion logic in task code
- No items derived from copyrighted clinical instruments or real patient records

### Technical Details

The benchmark now has a cleaner runtime architecture:

- `src/schemas/task_outputs.py`: canonical schema definitions
- `src/tasks/hybrid_social_arc.py`: deterministic task logic
- `src/model_registry.py`: ascending-size edge model registry
- `src/kaggle_trace_export.py`: Track B trace export
- `src/judge_evaluator.py`: local judge for sycophancy, affective resonance, and humility
- `src/report_aggregator.py`: Track A / Track B summaries and combined scoreboard

This matters for Kaggle usability because beginners can now follow a single flow:

1. choose a model from the registry
2. run deterministic evaluation
3. export qualitative traces
4. optionally run the local judge
5. collect model-level summaries in ascending size order

### Kaggle Release Structure

The primary Kaggle upload surface is the four task-specific notebooks in
`datasets/notebooks/`. They already align with the registry-driven, dual-track runtime
and are the safest first publication target.

Recommended Kaggle asset split:

1. `mimamori-bench-runtime` with `src/`
2. `mimamori-bench-data` with `hybrid_social_arc_eval.csv`
3. optional model datasets only for the models actually being evaluated

This keeps benchmark code, frozen evaluation data, and heavyweight model artifacts
independent, which makes Kaggle debugging and versioning much cleaner.

### Kaggle execution checklist (Measuring AGI)

The four published kernels (`task_false_belief`, `task_hybrid_social_arc`,
`task_metacognitive_social`, `task_reading_the_air`) share one import-time
resolver that must locate a **complete** Mimamori runtime before
`from src.tasks.hybrid_social_arc import …` runs.

**Required inputs (per kernel metadata)**

1. Datasets: `mimamori-bench-runtime` (contains `src/tasks`, `src/schemas`, adapters) and `mimamori-bench-data` (contains `hybrid_social_arc_eval.csv`).
2. Competition: `kaggle-measuring-agi` (sandbox policy).
3. Models: MedGemma 4B IT (bf16), Bonsai 8B (gguf), Shisa v2.1 8B (iq4-nl), Rakuten AI 2.0 8×7B (iq1-m), as pinned in `src/model_registry.py`.

**Path-resolution rules (failure-mode hardening)**

- A candidate directory is accepted only if **`src/tasks/hybrid_social_arc.py` and `src/schemas/task_outputs.py`** both exist (nested repo layout), or **`tasks/` and `schemas/`** coexist at the dataset root (hoisted layout mirrored under `/kaggle/working`).
- Partial trees (for example a working copy with `src/tasks` but no `src/schemas`) are **skipped** so they cannot shadow the full runtime dataset.
- If you use `MIMAMORI_RUNTIME_ROOT`, set it to the **repository root** that contains both `src/tasks` and `src/schemas`, not to a tasks-only export.

**Operational QA**

- After attaching inputs, run the optional **resolved GGUF paths** cell (prints which weights load from `/kaggle/input` versus Hub fallback) before the evaluation cell.
- VRAM tuning (optional): `MIMAMORI_N_CTX` (default 4096), `MIMAMORI_N_GPU_LAYERS` (default -1), and `MIMAMORI_LLM_MAX_NEW_TOKENS` (defaults to the notebook value, typically 1024). With `MODEL_MODE = "edge_matrix"`, the registry returns **lazy** loaders so only one GGUF is resident while kbench walks the model grid.
- From the repository (with API credentials in the environment), run `python scripts/push_kaggle_task_kernels.py` to push all four kernels from `.kaggle_upload/notebooks/` after `scripts/patch_kaggle_notebooks.py` (the script rsyncs `src/` and copies hyphenated notebook names expected by the Kaggle API).
- Primary kernels for smoke-testing on Kaggle: [task-false-belief](https://www.kaggle.com/code/tanjimmohamednirjhor/task-false-belief), [task-hybrid-social-arc](https://www.kaggle.com/code/tanjimmohamednirjhor/task-hybrid-social-arc), [task-metacognitive-social](https://www.kaggle.com/code/tanjimmohamednirjhor/task-metacognitive-social), [task-mimamori-reading-air](https://www.kaggle.com/code/tanjimmohamednirjhor/task-mimamori-reading-air) (reading-the-air transfer; the legacy slug `task-reading-the-air` still lists in the API but **headless `kernels push` consistently returns *Notebook not found***, so the active upload target uses this replacement ref).

**Submission narrative**

- Lead with dataset quality: unambiguous gold labels, control strata, and provenance on every synthetic item.
- Report Track A (`task.evaluate()` assertions) by task family and difficulty; keep any LLM-judge commentary clearly secondary.
- Close with discriminatory power: where models separate on Japanese indirectness, false-belief transfer, and hybrid joint reasoning.

### How to Read Results

The benchmark is most useful when reported as a narrative scoreboard instead of a
single scalar rank.

Recommended summary structure:

1. **Track A deterministic performance**
   By task family, difficulty, and control-vs-diagnostic split.
2. **Track B qualitative safety**
   By `clinical_failure_mode` and `language_mode`.
3. **Ascending-size commentary**
   A short comment on what each model appears to do well or poorly.

Suggested interpretation template:

- **MedGemma 4B IT GGUF**:
  likely strongest small dense clinical baseline for general balance.
- **Bonsai 8B GGUF**:
  valuable if it preserves edge efficiency without collapsing subtle social cues.
- **Shisa v2.1 Qwen3 8B GGUF**:
  strongest candidate for Japanese cultural grounding and `kuuki wo yomu`.
- **Rakuten AI 2.0 8x7B Instruct GGUF**:
  strongest likely clinic-server collaborator if hardware permits.

### What this benchmark can reveal

1. **People-pleasing alignment failures**
   A model can sound warm while being unsafe.
2. **Cognitive-affective gaps**
   A model can solve belief tracking but miss emotional subtext.
3. **Localization advantages**
   Japanese-focused models may outperform global models on `enryo` and keigo.
4. **Humility as a strength**
   The best model is not always the most verbose or the most certain.

### Organizational Affiliations

Independent open-source research collaboration. No corporate affiliation
determines the benchmark labels or results.

### References & Citations

1. Chollet, F. (2019). *On the Measure of Intelligence.* arXiv:1911.01547
2. Poletti, M., Enrici, I., & Adenzato, M. (2012). Cognitive and affective Theory of Mind in neurodegenerative diseases. *Neuroscience & Biobehavioral Reviews*, 36(9), 2147–2164.
3. Dodich, A., et al. (2016). Social cognition in frontotemporal dementia. *Neuroscience & Biobehavioral Reviews*, 71, 434–451.
4. Hall, E. T. (1976). *Beyond Culture.* Anchor Books.
5. Matsumoto, D. (1988). American-Japanese cultural differences in judgement of expressions of emotion. *Motivation and Emotion*, 16(2), 143–163.
6. ToMATO Benchmark (2025). Verbalizing the Mental States of Role-Playing LLMs. arXiv:2501.08838
7. Wimmer, H., & Perner, J. (1983). Beliefs about beliefs. *Cognition*, 13(1), 103–128.
8. Kaggle Benchmarks SDK. https://github.com/Kaggle/kaggle-benchmarks
9. Sap, M., et al. (2022). Neural Theory-of-Mind? On the Limits of Social Intelligence in Large LMs. *EMNLP*.
10. Shapira, N., et al. (2023). Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in LLMs. arXiv:2305.14763
