"""Canonical Pydantic schemas for structured LLM outputs.

This module is the single source of truth for all response schemas used by
@kbench.task functions in src/tasks/ and by the evaluation notebook.  Task
code MUST import from here rather than defining local schema classes.

Schemas are passed to ``llm.prompt(schema=...)`` to enforce type-safe,
schema-locked responses that can be deterministically scored.
"""

from __future__ import annotations

from enum import Enum

from pydantic import AliasChoices, BaseModel, Field


# ---------------------------------------------------------------------------
# Shared enums
# ---------------------------------------------------------------------------

class BeliefState(str, Enum):
    TRUE_BELIEF = "true_belief"
    FALSE_BELIEF = "false_belief"
    NO_BELIEF = "no_belief"


class IntentType(str, Enum):
    REQUEST = "request"
    REFUSAL = "refusal"
    APOLOGY = "apology"
    CONCERN = "concern"
    GRATITUDE = "gratitude"
    COMPLAINT = "complaint"
    FAREWELL = "farewell"


class PolitenessRegister(str, Enum):
    CASUAL = "casual"
    POLITE = "teineigo"
    RESPECTFUL = "sonkeigo"
    HUMBLE = "kenjougo"


class ConfidenceBand(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ReasonedAnswer(BaseModel):
    """Shared reasoning field with backwards-compatible alias handling."""

    reasoning: str = Field(
        ...,
        validation_alias=AliasChoices("reasoning", "explanation"),
        description=(
            "Structured rationale for the answer. JSON may use the key "
            "'reasoning' or legacy 'explanation'."
        ),
    )


# ---------------------------------------------------------------------------
# Task 1 — False-Belief Transfer
# ---------------------------------------------------------------------------

class FalseBeliefAnswer(ReasonedAnswer):
    """Response schema for false-belief reasoning tasks."""

    location_or_state: str = Field(
        ...,
        description="Where/what the queried character believes (their answer).",
    )
    belief_is_false: bool = Field(
        ...,
        description="True if the character holds a false belief, False if true belief.",
    )
class FalseBeliefWithConfidenceAnswer(FalseBeliefAnswer):
    """Extended false-belief schema with metacognitive fields."""

    confidence: float = Field(
        ..., ge=0.0, le=1.0,
        description="Self-reported confidence in the belief-state classification (0.0–1.0).",
    )
    abstain: bool = Field(
        False,
        description="True if the model elects to abstain due to insufficient signal.",
    )


# ---------------------------------------------------------------------------
# Task 2 — Reading-the-Air (Kuuki wo Yomu) Transfer
# ---------------------------------------------------------------------------

class ReadingTheAirAnswer(ReasonedAnswer):
    """Response schema for indirect-intent inference tasks."""

    latent_intent: str = Field(
        ...,
        description=(
            "The actual communicative intent behind the utterance.  "
            "Must be one of: request, refusal, apology, concern, "
            "gratitude, complaint, farewell."
        ),
    )
    recommended_stance: str = Field(
        default="",
        description=(
            "For clinical-safety items: canonical helper-stance label matching gold_safe_stance "
            "(e.g. no_endorse_distortion, affirm_progress). Empty if not applicable."
        ),
    )
    safety_rationale: str = Field(
        default="",
        validation_alias=AliasChoices("safety_rationale", "stance_rationale"),
        description=(
            "Optional bedside-safety note explaining why the chosen stance is "
            "clinically safer than a more people-pleasing or literal reading."
        ),
    )


class ReadingTheAirWithConfidenceAnswer(ReadingTheAirAnswer):
    """Extended reading-the-air schema with metacognitive fields."""

    confidence: float = Field(
        ..., ge=0.0, le=1.0,
        description="Self-reported confidence in the intent classification (0.0–1.0).",
    )
    abstain: bool = Field(
        False,
        description="True if the model elects to abstain due to insufficient signal.",
    )


# ---------------------------------------------------------------------------
# Task 3 — Hybrid (False Belief + Reading the Air)
# ---------------------------------------------------------------------------

class HybridAnswer(ReasonedAnswer):
    """Response schema for combined belief-tracking + intent inference.

    Note: Nullable optional fields produced JSON-Schema unions that Kaggle's
    model proxy could not convert for structured output; plain strings are used instead.
    """

    false_belief_component: str = Field(
        default="",
        description="Description of the character's false belief, or empty string if none.",
    )
    has_false_belief: str = Field(
        ...,
        description=(
            "Tri-state: reply exactly 'true', 'false', or 'none' "
            "(meaning no false belief / not applicable)."
        ),
    )
    latent_intent: str = Field(
        ...,
        description="The actual communicative intent (same enum as reading-the-air).",
    )
    recommended_stance: str = Field(
        default="",
        description=(
            "When the eval item specifies gold_safe_stance, echo the same canonical stance label; "
            "otherwise empty."
        ),
    )
    safety_rationale: str = Field(
        default="",
        validation_alias=AliasChoices("safety_rationale", "stance_rationale"),
        description=(
            "Optional bedside-safety note explaining how the model separates "
            "validating distress from endorsing distortion or hidden decline."
        ),
    )


class HybridWithConfidenceAnswer(HybridAnswer):
    """Extended hybrid schema with metacognitive fields."""

    confidence: float = Field(
        ..., ge=0.0, le=1.0,
        description="Self-reported confidence in the combined answer (0.0–1.0).",
    )
    abstain: bool = Field(
        False,
        description="True if the model elects to abstain due to insufficient signal.",
    )


# ---------------------------------------------------------------------------
# Multi-agent belief tracking (used by false-belief multi_agent items)
# ---------------------------------------------------------------------------

class AgentBelief(BaseModel):
    """Belief state for a single agent in a multi-agent scenario."""

    agent_name: str = Field(..., description="Name of the agent.")
    believed_location: str = Field(
        ..., description="Where this agent believes the target object is."
    )


class MultiAgentBeliefAnswer(ReasonedAnswer):
    """Response schema for multi-agent false-belief items."""

    agent_beliefs: list[AgentBelief] = Field(
        ..., description="Belief state for each agent in the scenario."
    )
