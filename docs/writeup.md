### Mimamori Fluid Intelligence
A Socio-Cognitive ARC Benchmark

### Team

**Nirjhor, Tanjim Mohamed**
Independent researcher focused on the intersection of cognitive science, culturally grounded NLP, and AGI measurement.

### Problem Statement

Current AI benchmarks overwhelmingly test knowledge retrieval and formal logic. They leave a critical blind spot: **socio-cognitive reasoning** — the ability to model what others believe, feel, and intend, especially when those signals are implicit.

This gap matters because real-world cognitive ability is deeply social. Research in cognitive neuroscience shows that false-belief reasoning (Theory of Mind) and pragmatic inference (understanding what people mean beyond what they literally say) are among the earliest and most sensitive indicators of cognitive sophistication. These capacities are cross-culturally fundamental but manifest differently depending on communication norms — particularly in high-context cultures like Japan, where indirect speech carries significant communicative weight (Hall, 1976; Matsumoto, 1988).

We address this gap with a benchmark that isolates two interrelated capabilities:

1. **False-belief reasoning** — Can the model track information asymmetry between characters and predict behaviour based on a character's *beliefs*, not reality?
2. **High-context indirect-intent inference** (*kuuki wo yomu*) — Can the model recognise that a speaker's polite, hedged, or trailing-off utterance carries a latent communicative intent (refusal, concern, farewell) that differs from the surface text?

We ground these tasks in Japanese eldercare dialogue — a domain where both faculties are simultaneously essential and where the reasoning demands are naturally complex.

### Task & Benchmark Construction

We adopt an **ARC-style few-shot transfer** paradigm. Each benchmark item consists of:

- **3 exemplars** that implicitly demonstrate a socio-cognitive rule (e.g., "absent characters retain outdated beliefs" or "mentioning environmental changes while dismissing them signals personal health concern").
- **1 unseen test scenario** where the model must generalise that rule to a novel context.

This structure tests *abstraction and transfer*, not memorisation — the core principle of the Abstraction and Reasoning Corpus (Chollet, 2019).

**Three task families** compose the benchmark, plus a **metacognitive overlay** that applies to selected items across all families:

| Task | Capability Tested | Scoring | Return Type |
|---|---|---|---|
| `false_belief_transfer` | Mental-state tracking under information asymmetry | Keyword location match + belief-state classification | `bool` |
| `reading_the_air_transfer` | Latent intent inference from indirect speech | Canonical intent label match after synonym normalisation | `bool` |
| `hybrid_social_arc` | Simultaneous belief tracking + intent inference | 2-component score (belief + intent) | `tuple[int, int]` |
| `metacognitive_social` | Primary task + confidence calibration + abstention | 3-component score (primary, abstention, calibration gap) | `tuple[int, int, float]` |

All scoring is **deterministic** — no LLM-as-judge in the primary evaluation loop. Pydantic schemas enforce type-safe, schema-locked responses via `llm.prompt(schema=...)`. Assertions use `kbench.assertions.assert_true()`. The full scoring specification, including normalisation tables and matching rules, is documented in `data/SCORING_SPEC.md`.

### Dataset

**Version**: `eval_v2_70items_20260401` (frozen split)

All 70 benchmark items are **author-created** with no real patient data. Each seed record includes explicit provenance fields (`source_type`, `author`, `license`, `derivation_notes`). The annotation rubric, ambiguity-rejection criteria, and acceptable-alternative policy are documented in `data/ANNOTATION_RUBRIC.md`.

**Distribution:**

| Family | Items | Controls | Diagnostic |
|---|---|---|---|
| False belief | 25 | 7 | 9 |
| Reading the air | 26 | 6 | 8 |
| Hybrid | 19 | 5 | 10 |

**Corner-case strata (44 unique)** span both established and novel failure modes:

| Category | Strata | What They Test |
|---|---|---|
| Classic | location change, temporal decay, second-order belief, multi-agent chains | Standard false-belief paradigm at increasing complexity |
| Shortcut traps | negation reversal, emotional distractor, emotional-word mismatch | Over-reliance on surface lexical cues |
| Social inference | indirect refusal, disguised request, keigo register, sarcasm-adjacent | Japanese high-context communication patterns |
| **Novel (v2)** | narrator-knowledge leakage, omission-as-signal, chronology reconstruction, second-order pragmatics | Paradigms easy for humans but systematically hard for LLMs |
| **Adversarial (v2)** | adversarial emotional bait, no-hidden-signal control | Emotional distraction and over-interpretation traps |
| **Metacognitive (v2)** | ambiguity calibration, expected abstention, high-confidence control, partial observation | Confidence calibration and knowing-when-you-don't-know |

**Metacognitive overlay**: 5 items require confidence scores and/or abstention decisions alongside the primary answer, testing whether the model knows when it is guessing.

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

**Quality gates:**

- Every item has exactly 3 exemplars and 1 test scenario with unambiguous gold labels
- 18 control items establish baselines (true-belief, surface-literal, direct-concern, perspective-swap, informed-return, no-belief, no-hidden-signal, high-confidence metacognitive)
- 27 diagnostic items target specific failure modes across 44 strata
- 5 metacognitive items test confidence calibration and abstention
- Scored fields exactly match the assertion logic in task code
- No items derived from copyrighted clinical instruments or real patient records

### Technical Details

**SDK integration.** Tasks use the `kaggle-benchmarks` SDK with `@kbench.task` decorators, `task.evaluate()` for batch execution over DataFrames, and `%choose` for leaderboard registration.

**Single source of truth.** All response schemas are defined in `src/schemas/task_outputs.py` and imported by both the task module (`src/tasks/hybrid_social_arc.py`) and the evaluation notebook. This eliminates drift between the two codepaths.

**Structured output.** Pydantic schemas (`FalseBeliefAnswer`, `ReadingTheAirAnswer`, `HybridAnswer`, and their `WithConfidence` variants) enforce schema-locked responses. The `llm.prompt(schema=...)` mechanism produces typed objects that are directly scorable.

**Multi-agent handling.** Items with `gold_answer_type: multi_agent` use a dedicated `MultiAgentBeliefAnswer` schema with per-agent structured beliefs, scored independently against a gold belief dictionary.

**Scoring strictness.** Location matching uses keyword extraction (all gold content words must appear in the prediction). Yes/no items use exact binary matching. Multi-agent items score each agent's belief independently. Intent normalisation uses a documented synonym table mapping to 7 canonical labels. Confidence calibration uses absolute gap between self-reported confidence and binary accuracy.

**Privacy design.** All inference is local to the Kaggle GPU. No data is transmitted to external APIs. The benchmark uses exclusively synthetic scenarios.

### Results, Insights, and Conclusions

The notebook produces six diagnostic analyses:

**1. Performance gradient by difficulty.** Accuracy is reported per difficulty tier (easy / medium / hard) both overall and per task family.

**2. Control vs non-control gap.** Control items should score near ceiling. The gap between control and non-control accuracy isolates the socio-cognitive reasoning capability the benchmark claims to measure.

**3. Corner-case stratum analysis.** Per-stratum accuracy identifies *where* models fail. The 44 strata expose specific failure modes invisible to aggregate accuracy.

**4. Hybrid integration penalty.** The difference between expected joint accuracy (product of standalone accuracies) and observed hybrid accuracy quantifies the cost of simultaneous socio-cognitive reasoning.

**5. Eval-tier analysis.** Core items provide the stable leaderboard signal. Diagnostic items probe specific failure modes.

**6. Metacognitive calibration.** Confidence-accuracy gap, abstention correctness, and confidence-band alignment reveal whether the model knows when it is guessing on socially ambiguous items.

**What this benchmark reveals that existing benchmarks cannot:**

| Prior Benchmark | What It Tests | What It Misses |
|---|---|---|
| ToMi / BigToM | Explicit false-belief QA | No few-shot transfer, no indirect communication |
| ToMATO | Role-playing Theory of Mind | No culturally grounded social inference, no transfer paradigm |
| JCommonsense / JNLI | Japanese NLP understanding | No Theory-of-Mind, no pragmatic intent |
| ARC-AGI | Abstract pattern transfer | No social, linguistic, or cultural content |
| Standard accuracy benchmarks | Raw correctness | No confidence calibration or metacognitive probing |
| **This benchmark** | **Few-shot transfer of socio-cognitive rules in culturally grounded scenarios with metacognitive overlay** | — |

Four phenomena this benchmark exposes:

1. **Integration failures**: Models that pass belief-tracking and intent-inference separately may fail when both are required simultaneously, revealing a cognitive architecture limitation.
2. **Shortcut vulnerability**: Models that over-rely on negation cues or emotional language fail on trap items where those cues are present but irrelevant to the underlying reasoning.
3. **Cultural-pragmatic blind spots**: The gap between surface-literal controls and indirect communication items quantifies a model's capacity for Japanese high-context social inference specifically.
4. **Metacognitive miscalibration**: Models that achieve reasonable accuracy but report uniformly high confidence reveal an inability to recognise their own uncertainty — a critical safety limitation in high-stakes socio-cognitive tasks.

### Organizational Affiliations

Independent open-source research collaboration. No corporate affiliation influences the benchmark design or evaluation.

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
