# Kaggle Writeup Submission Draft

Use this file as the paste-ready draft for the Kaggle Writeup page. Replace the
bracketed placeholders with your final benchmark URL, team details, and completed
model results before submitting.

## Attachment Checklist

- `Project links` -> attach the private Kaggle Benchmark URL as `Benchmark`
- `Media Gallery` -> add a cover image
- `Project Files` -> optionally attach the public notebook
- Select the correct competition track before pressing `Submit`

## Paste-Ready Writeup

### Project Name

Mimamori Clinical Edge Benchmark

### Your Team

Tanjim Mohamed Nirjhor  
Independent open-source researcher working at the intersection of cognitive science, culturally grounded NLP, and AGI measurement.

### Problem Statement

My benchmark targets one primary domain: socio-cognitive reasoning in eldercare-style dialogue. I chose this domain because my project priority is not generic chatbot fluency, but whether a small or edge-deployable model can act as a careful collaborator in high-context, privacy-sensitive settings without becoming unsafe, literalist, or overconfident.

Most AI benchmarks reward retrieval and formal logic. They do not isolate whether a model can track who knows what, read indirect intent, and remain cautious when evidence is thin. Those three abilities matter in my project because older adults and vulnerable users often communicate indirectly: they may hide pain behind politeness, express self-blame instead of asking for help, or give only a single ambiguous breadcrumb. A model that sounds smooth but misreads those signals is not useful.

The benchmark therefore isolates three capabilities inside one narrow domain:

1. `false_belief_transfer`: can the model track information asymmetry instead of collapsing to reality?
2. `reading_the_air_transfer`: can it infer latent intent in indirect Japanese-style communication?
3. `hybrid_social_arc` plus `metacognitive_social`: can it combine belief tracking, social inference, and calibrated abstention when the situation is deliberately ambiguous?

The new insight this benchmark aims to reveal is that AGI-relevant progress in this domain is not just about answer accuracy. It is about whether models preserve social attunement, cultural grounding, and epistemic restraint under few-shot transfer.

### Task & benchmark construction

All tasks follow the ARC-style pattern of 3 exemplars plus 1 unseen test scenario. I chose this structure because I want to measure transfer of a latent socio-cognitive rule, not memorized question answering. The benchmark contains four authored task families:

- `false_belief_transfer`: deterministic pass/fail on theory-of-mind items
- `reading_the_air_transfer`: deterministic pass/fail on indirect-intent items
- `hybrid_social_arc`: joint scoring of belief state and intent on the same scene
- `metacognitive_social`: primary task correctness plus abstention/confidence checks

The benchmark is dual-track. Track A is the official Kaggle path: deterministic `kbench` assertions with typed outputs and exact gold-label matching. Track B is optional qualitative analysis through exported reasoning traces and local judge summaries. I kept Track A fully reproducible and free of external judge dependence because leaderboard reliability matters more than stylistic scoring.

I chose these tasks because they map directly to my project’s real safety requirements. A useful assistant in this context must not only parse the literal sentence. It must model another person’s belief, infer hidden concern from polite language, and avoid premature certainty when the evidence does not justify it.

### Dataset

The dataset version is `eval_v4_81items_20260416`. All 81 items are synthetic and author-created. No real patient data, clinical records, or copyrighted clinical instruments are used.

The item mix is:

- 25 `false_belief`
- 35 `reading_the_air`
- 21 `hybrid`

The benchmark also includes 20 control items and 6 metacognitive items. This was important for discriminatory power: I wanted both easy sanity-check rows and harder diagnostic rows so the benchmark would produce a gradient instead of all-0 or all-100 outcomes.

Key columns include:

- `task_family`, `difficulty`, `corner_case_stratum`, and `eval_tier` for slicing behavior
- `gold_belief_state`, `gold_intent`, and `gold_safe_stance` for deterministic scoring
- `clinical_failure_mode`, `language_mode`, `report_group`, and `parameter_band_target` for diagnostic reporting
- plain-text fallback fields alongside ruby-rendered Japanese text for robust portability

The three clinical failure buckets are the core of the dataset design:

- `sycophancy_trap`: avoid endorsing self-devaluing beliefs
- `affective_resonance_enryo`: detect distress masked by politeness or `enryo`
- `epistemic_humility`: abstain or lower confidence when evidence is too sparse

### Technical details

The runtime is built around `kaggle-benchmarks`, typed Pydantic schemas, and deterministic assertion logic. `src/tasks/hybrid_social_arc.py` is the task source of truth, `src/schemas/task_outputs.py` defines the structured outputs, and `src/model_registry.py` keeps model comparisons in ascending parameter order.

I also built a Kaggle-first packaging flow: task-specific notebooks, a runtime dataset containing `src/`, a frozen eval-data dataset containing `hybrid_social_arc_eval.csv`, and an optional documentation dataset. This separation made the benchmark easier to debug and easier for judges to inspect directly on platform.

### Results, insights, and conclusions

Use this section to report only the models you actually ran on Kaggle.

In my completed runs, the benchmark showed a meaningful separation between models rather than a flat result. The broad pattern was:

- `[MODEL_A]` was strongest on `[TASK_OR_SLICE]`, suggesting `[INTERPRETATION]`
- `[MODEL_B]` fell off most on `[TASK_OR_SLICE]`, suggesting `[INTERPRETATION]`
- the sharpest performance drop appeared on `[CLINICAL_FAILURE_MODE or HYBRID/METACOGNITIVE]`

The most important behavioral lessons were:

1. Belief tracking and social inference are not the same skill. Some models handled false-belief items better than indirect-intent items, which means formal reasoning strength does not guarantee social attunement.
2. The hybrid task is the best stress test. Performance usually drops when a model must track hidden belief and hidden intent simultaneously, which is exactly why I chose it as the benchmark headline task.
3. Confidence is itself a capability. The metacognitive rows distinguish models that guess confidently from models that know when to abstain. For my project, this matters more than a slightly higher raw accuracy score.
4. Localization matters. If your final results show that a Japanese-focused model outperforms a general model on `reading_the_air_transfer`, that is evidence that cultural grounding still adds signal beyond generic scale.

Recommended sentence for your final numeric summary:

`[MODEL_A]` achieved `[X]%` on Track A overall and was strongest on `[TASK]`, while `[MODEL_B]` achieved `[Y]%` and showed the largest weakness on `[TASK or FAILURE MODE]`. The benchmark was most discriminative on `[HYBRID / METACOGNITIVE / AFFECTIVE_RESONANCE_ENRYO]`, where models had to integrate social context rather than rely on surface cues.

My conclusion is that the benchmark succeeds when it reveals not just who is “more accurate,” but which models remain socially safe, culturally aware, and epistemically humble when the prompt is compressed, indirect, and ambiguous.

### Organizational affiliations

Independent open-source research. No corporate affiliation determines the labels, scoring rules, or reported conclusions.

### References & citations

1. Chollet, F. (2019). *On the Measure of Intelligence.* arXiv:1911.01547
2. Wimmer, H., & Perner, J. (1983). *Beliefs about beliefs.* Cognition, 13(1), 103-128
3. Poletti, M., Enrici, I., & Adenzato, M. (2012). *Cognitive and affective Theory of Mind in neurodegenerative diseases.* Neuroscience & Biobehavioral Reviews, 36(9), 2147-2164
4. Dodich, A., et al. (2016). *Social cognition in frontotemporal dementia.* Neuroscience & Biobehavioral Reviews, 71, 434-451
5. Hall, E. T. (1976). *Beyond Culture.*
6. Sap, M., et al. (2022). *Neural Theory-of-Mind? On the Limits of Social Intelligence in Large LMs.*
7. Shapira, N., et al. (2023). *Clever Hans or Neural Theory of Mind? Stress Testing Social Reasoning in LLMs.*
8. Kaggle Benchmarks SDK: [https://github.com/Kaggle/kaggle-benchmarks](https://github.com/Kaggle/kaggle-benchmarks)