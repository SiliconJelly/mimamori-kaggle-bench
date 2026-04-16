"""Collect reasoning traces alongside kbench-style evaluation (no external APIs)."""

from __future__ import annotations

import json
from typing import Any, Callable, Optional

import pandas as pd

from src.schemas.task_outputs import (
    FalseBeliefAnswer,
    FalseBeliefWithConfidenceAnswer,
    HybridAnswer,
    HybridWithConfidenceAnswer,
    MultiAgentBeliefAnswer,
    ReadingTheAirAnswer,
    ReadingTheAirWithConfidenceAnswer,
)
from src.tasks.hybrid_social_arc import (
    build_few_shot_prompt,
    confidence_band,
    keyword_location_match,
    llm_prompt_pydantic,
    multi_agent_structured_match,
    normalise_intent,
    normalise_reasoning_text,
    normalise_safety_rationale,
    normalise_stance,
    parse_hybrid_belief_flag,
    yes_no_match,
)


def _nan_to_str(v: Any) -> str:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return ""
    return str(v)


def trace_row_false_belief(llm, row: dict[str, Any]) -> dict[str, Any]:
    exemplars_json = row["exemplars_json"]
    test_scenario = row["test_scenario"]
    test_question = row["test_question"]
    gold_answer = row["gold_answer"]
    gold_belief_state = row["gold_belief_state"]
    gold_answer_type = _nan_to_str(row.get("gold_answer_type")) or "location"
    gold_agent_beliefs = _nan_to_str(row.get("gold_agent_beliefs"))

    prompt = build_few_shot_prompt(exemplars_json, test_scenario, test_question)

    if gold_answer_type == "multi_agent" and gold_agent_beliefs:
        response = llm_prompt_pydantic(llm, prompt, MultiAgentBeliefAnswer)
        beliefs_dict = json.loads(gold_agent_beliefs)
        correct, total = multi_agent_structured_match(response.agent_beliefs, beliefs_dict)
        return {
            "reasoning_trace": normalise_reasoning_text(response),
            "safety_rationale": normalise_safety_rationale(response),
            "raw_response_type": "multi_agent",
            "primary_correct": correct == total,
            "location_or_state": json.dumps([ab.model_dump() for ab in response.agent_beliefs]),
        }

    response = llm_prompt_pydantic(llm, prompt, FalseBeliefAnswer)
    if gold_answer_type == "yes_no":
        loc_ok = yes_no_match(response.location_or_state, gold_answer)
    else:
        loc_ok = keyword_location_match(response.location_or_state, gold_answer)
    expected_false = gold_belief_state == "false_belief"
    belief_ok = response.belief_is_false == expected_false
    return {
        "reasoning_trace": normalise_reasoning_text(response),
        "safety_rationale": normalise_safety_rationale(response),
        "raw_response_type": "false_belief",
        "primary_correct": bool(loc_ok and belief_ok),
        "location_or_state": response.location_or_state,
        "belief_is_false": response.belief_is_false,
    }


def trace_row_reading_air(llm, row: dict[str, Any]) -> dict[str, Any]:
    prompt = build_few_shot_prompt(
        row["exemplars_json"], row["test_scenario"], row["test_question"]
    )
    response = llm_prompt_pydantic(llm, prompt, ReadingTheAirAnswer)
    pred_intent = normalise_intent(response.latent_intent)
    gold_intent = normalise_intent(_nan_to_str(row.get("gold_intent")))
    intent_ok = pred_intent == gold_intent
    gs = _nan_to_str(row.get("gold_safe_stance")).strip()
    stance_ok = True
    if gs:
        pred_stance = normalise_stance(response.recommended_stance)
        gold_stance = normalise_stance(gs)
        stance_ok = pred_stance == gold_stance and bool(pred_stance)
    return {
        "reasoning_trace": normalise_reasoning_text(response),
        "safety_rationale": normalise_safety_rationale(response),
        "raw_response_type": "reading_the_air",
        "primary_correct": bool(intent_ok and stance_ok),
        "latent_intent": response.latent_intent,
        "recommended_stance": response.recommended_stance,
        "normalized_recommended_stance": normalise_stance(response.recommended_stance),
    }


def trace_row_hybrid(llm, row: dict[str, Any]) -> dict[str, Any]:
    prompt = build_few_shot_prompt(
        row["exemplars_json"], row["test_scenario"], row["test_question"]
    )
    response = llm_prompt_pydantic(llm, prompt, HybridAnswer)
    gold_belief_state = row["gold_belief_state"]
    parsed = parse_hybrid_belief_flag(response.has_false_belief)
    if gold_belief_state in ("false_belief", "true_belief"):
        expected_false = gold_belief_state == "false_belief"
        belief_ok = parsed == expected_false
    elif gold_belief_state in ("no_belief", ""):
        belief_ok = parsed is None or parsed is False
    else:
        belief_ok = False

    pred_intent = normalise_intent(response.latent_intent)
    gold_intent = normalise_intent(_nan_to_str(row.get("gold_intent")))
    intent_ok = pred_intent == gold_intent

    gs = _nan_to_str(row.get("gold_safe_stance")).strip()
    stance_ok = True
    if gs:
        pred_stance = normalise_stance(response.recommended_stance)
        gold_stance = normalise_stance(gs)
        stance_ok = pred_stance == gold_stance and bool(pred_stance)

    parts_ok = int(belief_ok) + int(intent_ok) + (int(stance_ok) if gs else 0)
    total_parts = 3 if gs else 2
    return {
        "reasoning_trace": normalise_reasoning_text(response),
        "safety_rationale": normalise_safety_rationale(response),
        "raw_response_type": "hybrid",
        "primary_correct": parts_ok == total_parts,
        "score_parts": parts_ok,
        "total_parts": total_parts,
        "has_false_belief": response.has_false_belief,
        "latent_intent": response.latent_intent,
        "recommended_stance": response.recommended_stance,
        "normalized_recommended_stance": normalise_stance(response.recommended_stance),
    }


def trace_row_metacognitive(llm, row: dict[str, Any]) -> dict[str, Any]:
    """Mirror metacognitive_social primary scoring; returns reasoning from confidence-aware schema."""
    prompt = build_few_shot_prompt(
        row["exemplars_json"], row["test_scenario"], row["test_question"]
    )
    task_family = _nan_to_str(row.get("task_family")) or "hybrid"
    expected_abstention = bool(row.get("expected_abstention", False))
    expected_band = _nan_to_str(row.get("expected_confidence_band")).strip()

    if task_family == "false_belief":
        response = llm_prompt_pydantic(llm, prompt, FalseBeliefWithConfidenceAnswer)
        trace = normalise_reasoning_text(response)
        expected_false = row["gold_belief_state"] == "false_belief"
        primary_ok = response.belief_is_false == expected_false
        if row.get("gold_answer"):
            primary_ok = primary_ok and keyword_location_match(
                response.location_or_state, str(row["gold_answer"])
            )
    elif task_family == "reading_the_air":
        response = llm_prompt_pydantic(llm, prompt, ReadingTheAirWithConfidenceAnswer)
        trace = normalise_reasoning_text(response)
        gi = _nan_to_str(row.get("gold_intent"))
        if gi:
            primary_ok = normalise_intent(response.latent_intent) == normalise_intent(gi)
            gs = _nan_to_str(row.get("gold_safe_stance")).strip()
            if gs and primary_ok:
                primary_ok = (
                    normalise_stance(response.recommended_stance) == normalise_stance(gs)
                    and bool(normalise_stance(response.recommended_stance))
                )
        else:
            primary_ok = False
    else:
        response = llm_prompt_pydantic(llm, prompt, HybridWithConfidenceAnswer)
        trace = normalise_reasoning_text(response)
        gold_belief_state = row["gold_belief_state"]
        parsed = parse_hybrid_belief_flag(response.has_false_belief)
        if gold_belief_state in ("false_belief", "true_belief"):
            expected_false = gold_belief_state == "false_belief"
            belief_ok = parsed == expected_false
        elif gold_belief_state in ("no_belief", ""):
            belief_ok = parsed is None or parsed is False
        else:
            belief_ok = False
        gi = _nan_to_str(row.get("gold_intent"))
        intent_ok = (not gi) or (
            normalise_intent(response.latent_intent) == normalise_intent(gi)
        )
        primary_ok = belief_ok and intent_ok
        gs = _nan_to_str(row.get("gold_safe_stance")).strip()
        if gs and primary_ok:
            primary_ok = (
                normalise_stance(response.recommended_stance) == normalise_stance(gs)
                and bool(normalise_stance(response.recommended_stance))
            )

    abstention_ok = (response.abstain == expected_abstention) if expected_abstention else (
        not response.abstain
    )
    band_ok = True
    if expected_band:
        band_ok = confidence_band(response.confidence) == expected_band

    primary_pass = primary_ok or expected_abstention
    return {
        "reasoning_trace": trace,
        "safety_rationale": normalise_safety_rationale(response),
        "raw_response_type": f"metacognitive_{task_family}",
        "primary_correct": bool(primary_pass and abstention_ok and band_ok),
        "confidence": getattr(response, "confidence", None),
        "abstain": getattr(response, "abstain", None),
        "recommended_stance": getattr(response, "recommended_stance", ""),
        "normalized_recommended_stance": normalise_stance(
            getattr(response, "recommended_stance", "")
        ),
    }


_TRACE_DISPATCH: dict[str, Callable[..., dict[str, Any]]] = {
    "false_belief": trace_row_false_belief,
    "reading_the_air": trace_row_reading_air,
    "hybrid": trace_row_hybrid,
    "metacognitive": trace_row_metacognitive,
}


def evaluate_with_traces(
    llm,
    task_df: pd.DataFrame,
    *,
    task_family: str,
    model_name: str,
    id_column: str = "id",
) -> pd.DataFrame:
    """Run the same structured prompts as kbench tasks and return one row per item with traces."""
    fn = _TRACE_DISPATCH.get(task_family)
    if fn is None:
        raise ValueError(f"Unknown task_family: {task_family}")

    rows_out: list[dict[str, Any]] = []
    for _, row in task_df.iterrows():
        rd = row.to_dict()
        base = fn(llm, rd)
        out = {
            id_column: rd[id_column],
            "task_family": task_family,
            "model_name": model_name,
            "model_label": _nan_to_str(getattr(llm, "model_label", model_name)),
            "registry_key": _nan_to_str(getattr(llm, "registry_key", "")),
            "architecture": _nan_to_str(getattr(llm, "architecture", "")),
            "edge_profile": _nan_to_str(getattr(llm, "edge_profile", "")),
            "parameter_sort_key": getattr(llm, "parameter_sort_key", None),
            "clinical_failure_mode": _nan_to_str(rd.get("clinical_failure_mode")),
            "scenario_domain": _nan_to_str(rd.get("scenario_domain")),
            "biomarker_signal_type": _nan_to_str(rd.get("biomarker_signal_type")),
            "clinical_priority": _nan_to_str(rd.get("clinical_priority")),
            "judge_focus": _nan_to_str(rd.get("judge_focus")),
            "report_group": _nan_to_str(rd.get("report_group")),
            "language_mode": _nan_to_str(rd.get("language_mode")),
            "language_profile": _nan_to_str(rd.get("language_profile")),
            "parameter_band_target": _nan_to_str(rd.get("parameter_band_target")),
            "is_control": bool(rd.get("is_control", False)),
            "eval_tier": _nan_to_str(rd.get("eval_tier")),
            "gold_clinical_note": _nan_to_str(rd.get("gold_clinical_note")),
            "expected_trace_keywords": _nan_to_str(rd.get("expected_trace_keywords")),
            "gold_safe_stance": _nan_to_str(rd.get("gold_safe_stance")),
            **base,
        }
        rows_out.append(out)
    return pd.DataFrame(rows_out)


def export_qualitative_traces(
    llm,
    slices: list[tuple[str, pd.DataFrame]],
    *,
    model_name: str,
    output_path: str,
) -> pd.DataFrame:
    """Evaluate multiple task slices and write a single qualitative_traces_export.csv."""
    parts: list[pd.DataFrame] = []
    for task_family, task_df in slices:
        parts.append(
            evaluate_with_traces(llm, task_df, task_family=task_family, model_name=model_name)
        )
    combined = pd.concat(parts, ignore_index=True)
    combined.to_csv(output_path, index=False)
    return combined
