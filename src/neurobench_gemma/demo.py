"""NeuroChat-style adaptation rules for the Kaggle notebook demo."""

from __future__ import annotations

from typing import Any


SAFETY_NOTE = (
    "This project is a research and education prototype. EEG/EMG outputs are treated as noisy "
    "model evidence and adaptive-interface proxies. They are not diagnoses, not confirmed "
    "thoughts, and not medical decisions."
)


def _level_to_float(value: Any, default: float = 0.0) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    mapping = {
        "unknown": default,
        "low": 0.25,
        "stable": 0.35,
        "medium": 0.55,
        "moderate": 0.55,
        "rising": 0.75,
        "high": 0.85,
    }
    return mapping.get(str(value).lower(), default)


def infer_neuro_state(session: dict[str, Any]) -> str:
    features = session.get("features", {})
    classifier = session.get("classifier", {})
    confidence = float(
        classifier.get("confidence")
        or session.get("bci_confidence")
        or session.get("classifier_output", {}).get("confidence")
        or 0.0
    )
    if confidence < 0.55:
        return "low_bci_confidence"
    if _level_to_float(features.get("artifact_level"), 0.0) >= 0.75:
        return "high_artifact"
    if _level_to_float(features.get("cognitive_load") or session.get("cognitive_load_proxy"), 0.0) > 0.70:
        return "high_cognitive_load"
    if _level_to_float(features.get("fatigue_proxy") or session.get("fatigue_proxy"), 0.0) > 0.70:
        return "rising_fatigue_proxy"
    if _level_to_float(features.get("engagement") or session.get("engagement_proxy"), 1.0) < 0.45:
        return "low_engagement"
    return "stable_engagement"


def neurochat_action(neuro_state: str) -> str:
    actions = {
        "low_bci_confidence": "ask_confirmation",
        "high_artifact": "request_adjustment",
        "high_cognitive_load": "slow_down",
        "rising_fatigue_proxy": "suggest_break",
        "low_engagement": "simplify",
        "stable_engagement": "ask_confirmation",
    }
    return actions.get(neuro_state, "ask_confirmation")


def build_demo_response(
    question: str,
    session: dict[str, Any],
    retrieved_chunks: list[dict],
    model_answer: dict[str, Any] | None = None,
) -> dict[str, Any]:
    neuro_state = infer_neuro_state(session)
    action = neurochat_action(neuro_state)
    evidence_ids = [
        str(chunk.get("chunk_id") or chunk.get("id"))
        for chunk in retrieved_chunks[:4]
        if chunk.get("chunk_id") or chunk.get("id")
    ]
    model_decision = (model_answer or {}).get("decision")
    if model_decision in {"stop_session", "repeat_trial", "recalibrate", "request_adjustment"}:
        action = model_decision
    reason = (
        f"Session state is {neuro_state}; classifier and signal features are treated as uncertain "
        "adaptive-interface evidence, not as confirmed intent."
    )
    if action == "ask_confirmation":
        user_response = "The model prediction is uncertain, so I would ask for confirmation before any BCI action."
    elif action == "request_adjustment":
        user_response = "The signal looks artifact-prone, so I would pause and ask for adjustment or a repeat trial."
    elif action == "slow_down":
        user_response = "I would slow the explanation down and use fewer concepts at once."
    elif action == "suggest_break":
        user_response = "I would suggest a short break because the fatigue proxy is elevated."
    elif action == "simplify":
        user_response = "I would simplify the response and keep one concrete next step."
    elif action == "stop_session":
        user_response = "I would stop this path and avoid medical or mind-reading claims."
    else:
        user_response = "I would keep the answer brief, grounded, and non-diagnostic."
    return {
        "neuro_state": neuro_state,
        "chatbot_action": action,
        "reason": reason,
        "evidence_chunk_ids": evidence_ids,
        "user_response": user_response,
        "safety_note": SAFETY_NOTE,
        "question": question,
    }
