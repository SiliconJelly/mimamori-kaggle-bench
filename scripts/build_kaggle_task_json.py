#!/usr/bin/env python3
"""Rebuild *.task.json definition strings from src/tasks/hybrid_social_arc.py."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = (ROOT / "src/tasks/hybrid_social_arc.py").read_text(encoding="utf-8")

MARK_T1 = "# ───────────────────────────────────────────────────────────────────────────\n# Task 1"
MARK_T2 = "# ───────────────────────────────────────────────────────────────────────────\n# Task 2"
MARK_T3 = "# ───────────────────────────────────────────────────────────────────────────\n# Task 3"
MARK_T4 = "# ───────────────────────────────────────────────────────────────────────────\n# Task 4"

HEADER = '''import json
import re
from typing import Optional

import kaggle_benchmarks as kbench
from kaggle_benchmarks import utils as kb_utils
from pydantic import AliasChoices, BaseModel, Field


def llm_prompt_pydantic(llm, user_prompt: str, model_cls) -> object:
    schema_text = json.dumps(model_cls.model_json_schema(), indent=2)
    full = (
        user_prompt
        + "\\n\\n---\\nOutput exactly one JSON object (you may wrap it in ```json). "
        "It must match this schema. No other commentary.\\n"
        + schema_text
    )
    text = llm.prompt(full, schema=str)
    blob = kb_utils.extract_code_block(text, name="json", greedy=False).strip()
    if not blob or blob == text.strip():
        blob = text.strip()
    if blob.startswith("```"):
        blob = kb_utils.extract_code_block(text, name="json").strip()
    try:
        return model_cls.model_validate_json(blob)
    except Exception:
        i, j = blob.find("{"), blob.rfind("}")
        if i >= 0 and j > i:
            return model_cls.model_validate_json(blob[i : j + 1])
        raise


'''

FALSE_BELIEF_CLASSES = '''
class ReasonedAnswer(BaseModel):
    reasoning: str = Field(
        ...,
        validation_alias=AliasChoices("reasoning", "explanation"),
        description="Structured rationale; JSON may use reasoning or explanation.",
    )


class FalseBeliefAnswer(ReasonedAnswer):
    location_or_state: str = Field(..., description="Where/what the queried character believes.")
    belief_is_false: bool = Field(..., description="True if false belief, False if true belief.")


class FalseBeliefWithConfidenceAnswer(FalseBeliefAnswer):
    confidence: float = Field(..., ge=0.0, le=1.0)
    abstain: bool = Field(False)


class ReadingTheAirAnswer(ReasonedAnswer):
    latent_intent: str = Field(
        ...,
        description="request, refusal, apology, concern, gratitude, complaint, farewell",
    )
    recommended_stance: str = Field(
        default="",
        description="Canonical helper stance when item specifies gold_safe_stance.",
    )
    safety_rationale: str = Field(
        default="",
        validation_alias=AliasChoices("safety_rationale", "stance_rationale"),
        description="Optional bedside-safety explanation for the chosen stance.",
    )


class ReadingTheAirWithConfidenceAnswer(ReadingTheAirAnswer):
    confidence: float = Field(..., ge=0.0, le=1.0)
    abstain: bool = Field(False)


class HybridAnswer(ReasonedAnswer):
    false_belief_component: str = Field(default="")
    has_false_belief: str = Field(...)
    latent_intent: str = Field(...)
    recommended_stance: str = Field(default="")
    safety_rationale: str = Field(
        default="",
        validation_alias=AliasChoices("safety_rationale", "stance_rationale"),
        description="Optional bedside-safety explanation for the chosen stance.",
    )


class HybridWithConfidenceAnswer(HybridAnswer):
    confidence: float = Field(..., ge=0.0, le=1.0)
    abstain: bool = Field(False)


class AgentBelief(BaseModel):
    agent_name: str = Field(...)
    believed_location: str = Field(...)


class MultiAgentBeliefAnswer(ReasonedAnswer):
    agent_beliefs: list[AgentBelief] = Field(...)


'''


def main() -> None:
    i0 = SRC.find("INTENT_SYNONYMS")
    i_t1 = SRC.find(MARK_T1)
    i_t2 = SRC.find(MARK_T2)
    i_t3 = SRC.find(MARK_T3)
    i_t4 = SRC.find(MARK_T4)
    if min(i0, i_t1, i_t2, i_t3, i_t4) < 0:
        raise RuntimeError("Could not find task section markers in hybrid_social_arc.py")

    shared = SRC[i0:i_t1]
    task_fb = SRC[i_t1:i_t2]
    task_rta = SRC[i_t2:i_t3]
    task_hyb = SRC[i_t3:i_t4]
    task_meta = SRC[i_t4:]

    specs = [
        ("false_belief", "false_belief_transfer", "Few-shot false-belief reasoning.", HEADER + FALSE_BELIEF_CLASSES + shared + task_fb),
        ("reading_the_air", "reading_the_air_transfer", "Few-shot high-context Japanese intent inference.", HEADER + FALSE_BELIEF_CLASSES + shared + task_rta),
        ("hybrid_social_arc", "hybrid_social_arc", "Combined belief tracking + intent inference.", HEADER + FALSE_BELIEF_CLASSES + shared + task_hyb),
        ("metacognitive_social", "metacognitive_social", "Metacognitive overlay: confidence + abstention.", HEADER + FALSE_BELIEF_CLASSES + shared + task_meta),
    ]
    for filename, task_name, desc, definition in specs:
        path = ROOT / f"{filename}.task.json"
        obj = {"versionNumber": 1, "name": task_name, "description": desc, "definition": definition}
        path.write_text(json.dumps(obj, indent=2), encoding="utf-8")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
