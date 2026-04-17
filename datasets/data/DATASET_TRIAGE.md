# External Dataset Triage

Classification of candidate external datasets against Kaggle hackathon constraints.
All benchmark items must remain **synthetic, author-created, ARC-style, and deterministically scored**.

## Classification Key

- **Inspiration**: Use the task design paradigm to create new synthetic items. Do not import data directly.
- **Disallowed**: Cannot be used in any form due to licensing, real-data, or framing constraints.

No external dataset qualifies for direct inclusion because all benchmark items must be author-created synthetic scenarios with explicit provenance.

## Social Cognition Track

| Dataset | Classification | Rationale | What to Borrow |
|---|---|---|---|
| ToMi (Le et al., 2019) | Inspiration | Simulated false-belief stories; no licensing barrier but items are not synthetic originals | Multi-hop belief chains; container-transfer paradigms |
| ToMATO (2025) | Inspiration | Role-play conversations with info asymmetry; copyrighted benchmark items | Information-asymmetry conversation design; five mental-state categories |
| CogToM (2026) | Inspiration | Bilingual (EN/ZH) paradigm validated by 49 annotators | Paradigm diversity across 46 sub-tasks; bilingual item design |
| TMBench | Inspiration | Systematic 8-task / 31-ability social-cognition framework | Ability taxonomy; multiple-choice format for disambiguation |
| TactfulToM | Inspiration | White lies and prosocial deception in pragmatic reasoning | Prosocial motivation items; tactful vs. truthful response scoring |
| SocialIQA | Inspiration | Commonsense social reasoning with multiple-choice QA | Social-norm violation items; "what happens next" prediction structure |
| Ekman 60-Faces / RMET-36 | Disallowed | Copyrighted clinical instruments requiring licensing fees | N/A |
| Social Responsiveness Scale (SRS) | Disallowed | Proprietary clinical instrument | N/A |
| Smile Mimicry Dataset | Disallowed | Human-subject biometric video data from DataverseNL | N/A |

## Learning Track

| Dataset | Classification | Rationale | What to Borrow |
|---|---|---|---|
| ARC-AGI (Chollet, 2019) | Inspiration | Open-source; grid-based pattern transfer is the paradigm model | Few-shot transfer structure; difficulty calibration via grid complexity |
| Omniglot | Inspiration | One-shot character recognition across 50 alphabets | Rapid-adaptation paradigm; novel-concept generalisation structure |
| BabyAI | Inspiration | Grounded language learning in grid-world | Curricula-based complexity ramps; sample-efficiency measurement |
| Cognitive Lab (D3) | Inspiration | Learning-state assessment during interactive lessons | Engagement-as-signal detection; boredom vs. interest discrimination |

## Metacognition Track

| Dataset | Classification | Rationale | What to Borrow |
|---|---|---|---|
| TruthfulQA | Inspiration | Detecting common misconceptions and calibrating confidence | Calibration gap measurement; refusal-when-uncertain paradigm |
| MMLU-Pro (calibrated) | Inspiration | Advanced reasoning with confidence scoring | Confidence-accuracy gap as a scored metric |
| RAG-Truth / Self-Correction | Inspiration | Identifying errors in generated text | Self-monitoring loop; "look back and flag" task structure |
| Metacognition & Sense of Agency Dataset (Mendeley) | Inspiration | Raw performance + confidence judgment data | Confidence judgment overlay on existing task types |
| BRIEF Metacognition Index | Disallowed | Proprietary clinical instrument | N/A |

## Attention Track

| Dataset | Classification | Rationale | What to Borrow |
|---|---|---|---|
| Needle In A Haystack (NIAH) | Inspiration | Fact retrieval from very long context windows | Distractor-loaded long-context scenario design |
| SCROLLS | Inspiration | Long-context summarisation and QA | Information prioritisation under noise |
| MIT Saliency Benchmark | Disallowed | Human gaze data; image-based (not text-only) | N/A |
| Cognitive Lab (D1/D2) | Inspiration | Sustained attention during N-back / mental subtraction | Vigilance degradation paradigm |
| Eye Tracking Datasets | Disallowed | Human-subject biometric data | N/A |

## Executive Functions Track

| Dataset | Classification | Rationale | What to Borrow |
|---|---|---|---|
| OpenCogData (Executive Control) | Inspiration | Individual-difference data for WM and attention control | Working-memory update paradigm structure |
| WCST (Wisconsin Card Sorting) | Inspiration | Cognitive flexibility measurement paradigm | Rule-switching under ambiguity; perseveration detection |
| Stroop Color-Word Test | Inspiration | Inhibitory control and interference paradigm | Interference items where intuitive answer is wrong |
| Tower of Hanoi | Inspiration | Multi-step planning and recursive problem-solving | Look-ahead planning without execution |
| PlanBench (PDDL) | Inspiration | PDDL-based planning problems | Action-sequence generation; goal-state verification |
| GSM8K | Inspiration | Multi-step mathematical reasoning | Sub-step decomposition; working-memory load |

## Clinical / Real-Patient Data (All Disallowed)

| Dataset | Classification | Rationale |
|---|---|---|
| DementiaBank | Disallowed | Real patient speech transcripts; clinical data |
| Pitt Corpus | Disallowed | Real patient speech data from University of Pittsburgh |
| ADReSS Challenge | Disallowed | Real patient audio + transcripts for Alzheimer's detection |
| Any EEG / fMRI datasets | Disallowed | Human-subject biometric data |

## How Inspiration Translates to Implementation

For each "Inspiration" dataset, the workflow is:

1. Study the task paradigm and failure-mode taxonomy
2. Author new synthetic scenarios in Japanese eldercare context
3. Structure as ARC-style few-shot exemplars + unseen test
4. Assign deterministic gold labels and scoring rules
5. Record provenance as `source_type: author_created` with `derivation_notes` crediting the paradigm origin
