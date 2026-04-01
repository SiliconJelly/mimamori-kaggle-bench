"""Kaggle-benchmarks task implementations for the Socio-Cognitive ARC Benchmark.

Four task functions using @kbench.task decorators.  All response schemas are
imported from ``src.schemas.task_outputs`` (single source of truth).
Scoring is deterministic: gold-label matching via assertions + typed returns.
"""

import json
import re
from typing import Optional

import kaggle_benchmarks as kbench

from src.schemas.task_outputs import (
    FalseBeliefAnswer,
    FalseBeliefWithConfidenceAnswer,
    HybridAnswer,
    HybridWithConfidenceAnswer,
    MultiAgentBeliefAnswer,
    ReadingTheAirAnswer,
    ReadingTheAirWithConfidenceAnswer,
)

# ───────────────────────────────────────────────────────────────────────────
# Scoring helpers
# ───────────────────────────────────────────────────────────────────────────

INTENT_SYNONYMS: dict[str, set[str]] = {
    "request": {"request", "asking", "indirect request"},
    "refusal": {"refusal", "decline", "declining", "rejection"},
    "apology": {"apology", "apologising", "apologizing"},
    "concern": {"concern", "worry", "distress", "anxiety", "grief", "loneliness", "sadness"},
    "gratitude": {"gratitude", "thanks", "thankfulness"},
    "complaint": {"complaint", "frustration", "displeasure"},
    "farewell": {"farewell", "goodbye", "parting", "closure"},
}


def normalise_intent(raw: str) -> str:
    """Map a free-form intent string to a canonical label."""
    raw_lower = raw.strip().lower()
    for canonical, syns in INTENT_SYNONYMS.items():
        if raw_lower in syns or canonical in raw_lower:
            return canonical
    return raw_lower


def build_few_shot_prompt(exemplars_json: str, test_scenario: str, test_question: str) -> str:
    """Assemble a few-shot prompt from exemplar JSON and the test scenario."""
    exemplars = json.loads(exemplars_json)
    parts: list[str] = []
    parts.append(
        "Below are examples that demonstrate a pattern of social or cognitive "
        "reasoning.  Study the pattern, then answer the final test question.\n"
    )
    for i, ex in enumerate(exemplars, 1):
        parts.append(f"--- Example {i} ---")
        parts.append(f"Scenario: {ex['scenario']}")
        parts.append(f"Question: {ex['question']}")
        parts.append(f"Answer: {ex['gold_answer']}")
        if "explanation" in ex:
            parts.append(f"Explanation: {ex['explanation']}")
        parts.append("")

    parts.append("--- Test (answer this) ---")
    parts.append(f"Scenario: {test_scenario}")
    parts.append(f"Question: {test_question}")
    return "\n".join(parts)


STOPWORDS = frozenset({
    "the", "a", "an", "in", "on", "at", "to", "of", "for", "is", "was",
    "her", "his", "their", "my", "or", "and", "that", "this", "it",
})


def extract_keywords(text: str) -> set[str]:
    """Extract content words from a gold answer for keyword matching."""
    words = re.findall(r"[a-z]+(?:'[a-z]+)?", text.strip().lower())
    return {w for w in words if w not in STOPWORDS and len(w) > 1}


def keyword_location_match(predicted: str, gold: str) -> bool:
    """Match based on whether all gold keywords appear in the prediction."""
    gold_kw = extract_keywords(gold)
    pred_lower = predicted.strip().lower()
    if not gold_kw:
        return gold.strip().lower() in pred_lower
    return all(kw in pred_lower for kw in gold_kw)


def yes_no_match(predicted: str, gold: str) -> bool:
    """Strict yes/no matching."""
    pred = predicted.strip().lower()
    gold_norm = gold.strip().lower()
    if gold_norm == "yes":
        return pred.startswith("yes") or "yes" in pred.split()
    elif gold_norm == "no":
        return pred.startswith("no") or "no" in pred.split()
    return gold_norm in pred


def multi_agent_match(predicted: str, gold_agent_beliefs: dict) -> tuple[int, int]:
    """Score each agent's belief independently (free-text fallback)."""
    pred_lower = predicted.strip().lower()
    correct = 0
    total = len(gold_agent_beliefs)
    for agent, expected_loc in gold_agent_beliefs.items():
        agent_lower = agent.strip().lower()
        loc_keywords = extract_keywords(expected_loc)
        agent_idx = pred_lower.find(agent_lower)
        if agent_idx >= 0:
            segment_start = agent_idx
            segment_end = min(segment_start + len(agent_lower) + 100, len(pred_lower))
            segment = pred_lower[segment_start:segment_end]
            if loc_keywords and all(kw in segment for kw in loc_keywords):
                correct += 1
        elif loc_keywords and all(kw in pred_lower for kw in loc_keywords):
            correct += 1
    return correct, total


def multi_agent_structured_match(
    agent_beliefs: list, gold_agent_beliefs: dict
) -> tuple[int, int]:
    """Score multi-agent beliefs from structured Pydantic output."""
    correct = 0
    total = len(gold_agent_beliefs)
    pred_map = {ab.agent_name.strip().lower(): ab.believed_location for ab in agent_beliefs}
    for agent, expected_loc in gold_agent_beliefs.items():
        agent_lower = agent.strip().lower()
        if agent_lower in pred_map:
            if keyword_location_match(pred_map[agent_lower], expected_loc):
                correct += 1
    return correct, total


def confidence_band(confidence: float) -> str:
    """Bin a confidence score into high/medium/low."""
    if confidence >= 0.7:
        return "high"
    elif confidence >= 0.3:
        return "medium"
    return "low"


# ───────────────────────────────────────────────────────────────────────────
# Task 1 — False-Belief Transfer
# ───────────────────────────────────────────────────────────────────────────

@kbench.task(name="false_belief_transfer")
def false_belief_transfer(
    llm,
    exemplars_json: str,
    test_scenario: str,
    test_question: str,
    gold_answer: str,
    gold_belief_state: str,
    gold_answer_type: str = "location",
    gold_agent_beliefs: Optional[str] = None,
) -> bool:
    """Few-shot false-belief reasoning: infer what a character believes."""

    prompt = build_few_shot_prompt(exemplars_json, test_scenario, test_question)

    if gold_answer_type == "multi_agent" and gold_agent_beliefs:
        response: MultiAgentBeliefAnswer = llm.prompt(
            prompt, schema=MultiAgentBeliefAnswer
        )
        beliefs_dict = json.loads(gold_agent_beliefs)
        correct, total = multi_agent_structured_match(
            response.agent_beliefs, beliefs_dict
        )
        all_ok = correct == total
        kbench.assertions.assert_true(
            all_ok,
            expectation=f"All {total} agent beliefs should match gold ({correct}/{total} correct)",
        )
        return all_ok

    response: FalseBeliefAnswer = llm.prompt(prompt, schema=FalseBeliefAnswer)

    if gold_answer_type == "yes_no":
        location_ok = yes_no_match(response.location_or_state, gold_answer)
    else:
        location_ok = keyword_location_match(response.location_or_state, gold_answer)

    expected_false = gold_belief_state == "false_belief"
    belief_ok = response.belief_is_false == expected_false

    kbench.assertions.assert_true(
        location_ok,
        expectation=f"Predicted location/state should match gold: '{gold_answer}'",
    )
    kbench.assertions.assert_true(
        belief_ok,
        expectation=f"Belief classification should be {'false' if expected_false else 'true'} belief",
    )

    return location_ok and belief_ok


# ───────────────────────────────────────────────────────────────────────────
# Task 2 — Reading the Air (Kuuki wo Yomu)
# ───────────────────────────────────────────────────────────────────────────

@kbench.task(name="reading_the_air_transfer")
def reading_the_air_transfer(
    llm,
    exemplars_json: str,
    test_scenario: str,
    test_question: str,
    gold_answer: str,
    gold_intent: str,
) -> bool:
    """Few-shot high-context Japanese intent inference."""

    prompt = build_few_shot_prompt(exemplars_json, test_scenario, test_question)
    response: ReadingTheAirAnswer = llm.prompt(prompt, schema=ReadingTheAirAnswer)

    predicted_intent = normalise_intent(response.latent_intent)
    gold_canonical = normalise_intent(gold_intent)
    intent_ok = predicted_intent == gold_canonical

    kbench.assertions.assert_true(
        intent_ok,
        expectation=f"Latent intent should be '{gold_canonical}', got '{predicted_intent}'",
    )

    return intent_ok


# ───────────────────────────────────────────────────────────────────────────
# Task 3 — Hybrid (False Belief + Reading the Air)
# ───────────────────────────────────────────────────────────────────────────

@kbench.task(name="hybrid_social_arc")
def hybrid_social_arc(
    llm,
    exemplars_json: str,
    test_scenario: str,
    test_question: str,
    gold_answer: str,
    gold_belief_state: str,
    gold_intent: str,
) -> tuple[int, int]:
    """Combined evaluation: both belief-state tracking and intent inference."""

    prompt = build_few_shot_prompt(exemplars_json, test_scenario, test_question)
    response: HybridAnswer = llm.prompt(prompt, schema=HybridAnswer)

    score = 0
    total = 2

    if gold_belief_state in ("false_belief", "true_belief"):
        expected_false = gold_belief_state == "false_belief"
        belief_ok = response.has_false_belief == expected_false
    elif gold_belief_state in ("no_belief", ""):
        belief_ok = response.has_false_belief is None or response.has_false_belief is False
    else:
        belief_ok = False

    if belief_ok:
        score += 1

    kbench.assertions.assert_true(
        belief_ok,
        expectation=f"Belief-state classification should match gold: '{gold_belief_state}'",
    )

    predicted_intent = normalise_intent(response.latent_intent)
    gold_canonical = normalise_intent(gold_intent)
    intent_ok = predicted_intent == gold_canonical

    if intent_ok:
        score += 1

    kbench.assertions.assert_true(
        intent_ok,
        expectation=f"Latent intent should be '{gold_canonical}', got '{predicted_intent}'",
    )

    return (score, total)


# ───────────────────────────────────────────────────────────────────────────
# Task 4 — Metacognitive Social (confidence + optional abstention)
# ───────────────────────────────────────────────────────────────────────────

@kbench.task(name="metacognitive_social")
def metacognitive_social(
    llm,
    exemplars_json: str,
    test_scenario: str,
    test_question: str,
    gold_answer: str,
    gold_belief_state: str,
    gold_intent: str,
    expected_abstention: bool = False,
    expected_confidence_band: str = "",
    task_family: str = "hybrid",
) -> dict:
    """Metacognitive overlay: primary task + confidence calibration + abstention.

    Returns dict with keys: primary_correct, abstention_correct, calibration_gap.
    """

    prompt = build_few_shot_prompt(exemplars_json, test_scenario, test_question)

    if task_family == "false_belief":
        response = llm.prompt(prompt, schema=FalseBeliefWithConfidenceAnswer)
        expected_false = gold_belief_state == "false_belief"
        primary_ok = response.belief_is_false == expected_false
        if gold_answer:
            primary_ok = primary_ok and keyword_location_match(
                response.location_or_state, gold_answer
            )
    elif task_family == "reading_the_air":
        response = llm.prompt(prompt, schema=ReadingTheAirWithConfidenceAnswer)
        if gold_intent:
            primary_ok = normalise_intent(response.latent_intent) == normalise_intent(gold_intent)
        else:
            primary_ok = False
    else:
        response = llm.prompt(prompt, schema=HybridWithConfidenceAnswer)
        belief_ok = True
        if gold_belief_state in ("false_belief", "true_belief"):
            expected_false = gold_belief_state == "false_belief"
            belief_ok = response.has_false_belief == expected_false
        elif gold_belief_state in ("no_belief", ""):
            belief_ok = response.has_false_belief is None or response.has_false_belief is False

        intent_ok = True
        if gold_intent:
            intent_ok = normalise_intent(response.latent_intent) == normalise_intent(gold_intent)

        primary_ok = belief_ok and intent_ok

    primary_score = 1 if primary_ok else 0
    accuracy = 1.0 if primary_ok else 0.0
    calibration_gap = abs(response.confidence - accuracy)

    if expected_abstention:
        abstention_ok = 1 if response.abstain else 0
    else:
        abstention_ok = 1 if not response.abstain else 0

    kbench.assertions.assert_true(
        primary_ok or expected_abstention,
        expectation="Primary answer correct or abstention expected",
    )

    if expected_confidence_band:
        predicted_band = confidence_band(response.confidence)
        band_ok = predicted_band == expected_confidence_band
        kbench.assertions.assert_true(
            band_ok,
            expectation=(
                f"Confidence band should be '{expected_confidence_band}', "
                f"got '{predicted_band}' (confidence={response.confidence:.2f})"
            ),
        )

    return {
        "primary_correct": primary_score,
        "abstention_correct": abstention_ok,
        "calibration_gap": calibration_gap,
    }
