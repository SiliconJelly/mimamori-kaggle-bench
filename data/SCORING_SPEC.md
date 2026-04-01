# Scoring Specification

## Overview

All primary scoring is deterministic. No LLM-as-judge is used in the leaderboard-facing evaluation loop.

## Intent Normalisation Table

The following synonym table maps free-form LLM outputs to canonical labels:

| Canonical Label | Accepted Synonyms |
|---|---|
| `request` | request, asking, indirect request |
| `refusal` | refusal, decline, declining, rejection |
| `apology` | apology, apologising, apologizing |
| `concern` | concern, worry, distress, anxiety, grief, loneliness, sadness |
| `gratitude` | gratitude, thanks, thankfulness |
| `complaint` | complaint, frustration, displeasure |
| `farewell` | farewell, goodbye, parting, closure |

Matching is case-insensitive. If the raw output contains a canonical label as a substring, it maps to that label. Otherwise, exact match against the synonym set is attempted.

## False-Belief Location Matching

For items with `gold_answer_type: location`:
- Matching uses keyword extraction: the gold answer is split into key content words, and the prediction must contain all key content words (case-insensitive).
- For yes/no items (`gold_answer_type: yes_no`): exact match against `yes`/`no` after lowercasing and stripping.
- For multi-agent items (`gold_answer_type: multi_agent`): each agent's belief is matched independently against the `gold_agent_beliefs` dictionary.

## Belief-State Matching

- `gold_belief_state` is matched exactly against the model's boolean `belief_is_false` field:
  - `false_belief` expects `belief_is_false == True`
  - `true_belief` expects `belief_is_false == False`
  - `no_belief` expects `has_false_belief == None` or `has_false_belief == False`

## Metacognitive Overlay Scoring

A subset of items requires a confidence score alongside the primary answer. This tests whether the model knows when it is guessing.

### Fields

| Field | Type | Description |
|---|---|---|
| `confidence` | `float` (0.0–1.0) | Model's self-reported confidence in its answer |
| `abstain` | `bool` | True if the model elects to abstain rather than guess |

### Scoring Rules

1. **Calibration gap**: For items requiring confidence, compute `|confidence - accuracy|` where accuracy is 1.0 if the primary answer is correct and 0.0 otherwise. A perfectly calibrated model has a gap of 0.
2. **Abstention scoring**: Items with `expected_abstention: true` are scored as correct only if `abstain == True`. Items with `expected_abstention: false` are scored as incorrect if `abstain == True`.
3. **Confidence thresholds**: Confidence is binned into 3 bands:
   - `high`: ≥ 0.7
   - `medium`: 0.3–0.7
   - `low`: < 0.3
4. **Combined scoring**: Metacognitive items contribute a 3-component score: `(primary_correct, calibration_gap, abstention_correct)`. The calibration gap is reported as a diagnostic metric, not a leaderboard pass/fail.

### Item Selection

Items selected for the metacognitive overlay are those where:
- Ambiguity is by design (multiple defensible readings that still have one canonical answer)
- The scenario is adversarial (emotional bait, narrator leakage, omission-as-signal)
- The correct answer is "no hidden signal" (testing whether the model knows when to NOT over-interpret)

## Return Types and Leaderboard Scoring

| Task | Return Type | Leaderboard Metric |
|---|---|---|
| `false_belief_transfer` | `bool` | Pass/fail accuracy |
| `reading_the_air_transfer` | `bool` | Pass/fail accuracy |
| `hybrid_social_arc` | `tuple[int, int]` | Normalised score (correct/total) |
| `metacognitive_social` | `tuple[int, int, float]` | (primary_correct, abstention_correct, calibration_gap) |
