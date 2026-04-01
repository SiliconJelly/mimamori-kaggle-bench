"""Canonical Pydantic schemas for structured LLM outputs.

This module is the single source of truth for all response schemas used by
@kbench.task functions in src/tasks/ and by the evaluation notebook.  Task
code MUST import from here rather than defining local schema classes.

Schemas are passed to ``llm.prompt(schema=...)`` to enforce type-safe,
schema-locked responses that can be deterministically scored.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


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


# ---------------------------------------------------------------------------
# Task 1 — False-Belief Transfer
# ---------------------------------------------------------------------------

class FalseBeliefAnswer(BaseModel):
    """Response schema for false-belief reasoning tasks."""

    location_or_state: str = Field(
        ...,
        description="Where/what the queried character believes (their answer).",
    )
    belief_is_false: bool = Field(
        ...,
        description="True if the character holds a false belief, False if true belief.",
    )
    reasoning: str = Field(
        ...,
        description="Step-by-step explanation of the mental-state inference.",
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

class ReadingTheAirAnswer(BaseModel):
    """Response schema for indirect-intent inference tasks."""

    latent_intent: str = Field(
        ...,
        description=(
            "The actual communicative intent behind the utterance.  "
            "Must be one of: request, refusal, apology, concern, "
            "gratitude, complaint, farewell."
        ),
    )
    explanation: str = Field(
        ...,
        description="Explain how social/contextual cues reveal the latent intent.",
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

class HybridAnswer(BaseModel):
    """Response schema for combined belief-tracking + intent inference."""

    false_belief_component: Optional[str] = Field(
        None,
        description="Description of the character's false belief, or null if none.",
    )
    has_false_belief: Optional[bool] = Field(
        None,
        description="True if a false belief is present, False if not, null if N/A.",
    )
    latent_intent: str = Field(
        ...,
        description="The actual communicative intent (same enum as reading-the-air).",
    )
    reasoning: str = Field(
        ...,
        description="Combined reasoning covering both belief state and social inference.",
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


class MultiAgentBeliefAnswer(BaseModel):
    """Response schema for multi-agent false-belief items."""

    agent_beliefs: list[AgentBelief] = Field(
        ..., description="Belief state for each agent in the scenario."
    )
    reasoning: str = Field(
        ..., description="Explanation of each agent's information access."
    )
