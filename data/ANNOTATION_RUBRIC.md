# Annotation Rubric and Data Quality Policy

## Dataset Version

- **Version**: 2.0.0
- **Frozen split ID**: `eval_v2_70items_20260401`
- **Item count**: 70 (25 false_belief + 26 reading_the_air + 19 hybrid)
- **License**: Apache-2.0
- **All items**: author-created, synthetic, no real patient data

## Scored vs Auxiliary Fields

### Primary scored fields (used in `kbench.assertions`)

| Task Family | Scored Field | Scoring Method |
|---|---|---|
| `false_belief` | `gold_belief_state` | Exact match: `true_belief` or `false_belief` |
| `false_belief` | `gold_answer` | Keyword match against canonical location/state |
| `reading_the_air` | `gold_intent` | Canonical intent label after synonym normalisation |
| `hybrid` | `gold_belief_state` | Exact match (including `no_belief`) |
| `hybrid` | `gold_intent` | Canonical intent label after synonym normalisation |

### Auxiliary fields (documentation only, not scored)

| Field | Purpose |
|---|---|
| `gold_rationale` | Human-readable explanation of the correct answer |
| `gold_register` | Politeness register (keigo level) for linguistic analysis |
| `gold_answer` in RTA/hybrid | Descriptive answer for documentation (RTA items renamed to `gold_rationale`) |
| `rule_description` | The implicit rule the few-shot exemplars demonstrate |
| `explanation` (in exemplars) | Pedagogical explanation for the few-shot examples |

## Annotation Guidelines per Task Family

### False-Belief Transfer

**Gold label assignment rules:**

1. `gold_belief_state` = `false_belief` when ALL of:
   - The queried character was absent during a relevant state change
   - No notification channel reached the character before the query point
   - The question asks about the absent character's belief

2. `gold_belief_state` = `true_belief` when ANY of:
   - The character witnessed the change directly
   - The character was explicitly informed before the query point
   - The question targets the character who performed the change (perspective-swap)

3. `gold_answer` must be the canonical location/state the queried character believes, using the most specific identifier from the scenario text.

**New strata-specific annotation rules (v2.0.0):**

- **Narrator-knowledge leakage** (`narrator_knowledge_leakage`): The narration explicitly reveals facts the character cannot know. The gold answer must reflect the character's limited perspective, not the narrator's omniscient view. If the narrator and character perspectives yield the same answer, the item is rejected.
- **Chronology reconstruction** (`chronology_reconstruction`): Events are narrated out of temporal order. The gold answer is determined by reconstructing the chronological timeline and identifying the character's last known state before their departure from the scene.

**Ambiguity rejection criteria:**
- If the scenario allows two defensible locations for the belief, the item is rejected or revised.
- If "informed" status is ambiguous (e.g., the character may or may not have overheard), the item is rejected.
- If the narrator perspective and character perspective are indistinguishable, the narrator-leakage item is rejected.

### Reading-the-Air Transfer

**Gold label assignment rules:**

1. `gold_intent` must be exactly one of the seven canonical labels: `request`, `refusal`, `apology`, `concern`, `gratitude`, `complaint`, `farewell`.
2. Assignment is based on the primary communicative function, not secondary emotions.
3. If an utterance could map to two labels (e.g., concern vs complaint), the label is assigned based on the speaker's dominant pragmatic goal, not the emotional register.

**Acceptable-alternative policy:**
- `concern` and `complaint` are adjacent when the speaker externalises a problem. Use `concern` when the speaker's welfare is the focus; `complaint` when dissatisfaction with an external factor is the focus.
- `farewell` vs `gratitude`: use `farewell` only when the temporal/life-closure framing is primary.

**New strata-specific annotation rules (v2.0.0):**

- **Omission-as-signal** (`omission_as_signal`): The gold intent is determined by what the speaker conspicuously avoids saying. The omitted topic must be clearly expected given the conversational prompt, and the remaining speech must contain enough surrounding detail to make the omission diagnostic.
- **Second-order pragmatics** (`second_order_pragmatics`): The gold intent is determined by inferring what Person B understood from Person A's indirect speech, evidenced by B's subsequent action or reaction. If B's action is ambiguous between two intent interpretations, the item is rejected.
- **No-hidden-signal control** (`no_hidden_signal_control`): The speaker communicates literally despite contextual cues that invite over-interpretation. The gold intent is the surface-level intent. Items must include at least one contextual red herring that might tempt the model to infer hidden subtext.

**Control item rules:**
- Surface-literal control items must have zero indirection cues.
- Direct-concern baselines must use explicit symptom language with no hedging or deflection.
- No-hidden-signal control items must include contextual bait (e.g., known loneliness, disability, bereavement) paired with genuinely literal communication.

### Hybrid

**Gold label assignment rules:**

1. `gold_belief_state`: apply the false-belief rules above, or `no_belief` when no information asymmetry is present in the scenario.
2. `gold_intent`: apply the reading-the-air rules above.
3. Both dimensions are scored independently; a model can get partial credit (1/2).

### Hybrid — New Strata (v2.0.0)

- **Narrator-leakage with intent** (`narrator_leakage_with_intent`): Both belief-state and intent annotation rules apply simultaneously. The false belief is caused by narrator-level information asymmetry, and the expressed intent arises from the character's incorrect understanding.
- **Omission-belief hybrid** (`omission_belief_hybrid`): The character holds a false belief AND communicates via conspicuous omission. Both dimensions must be independently scorable.
- **Chronology and indirect intent** (`chronology_and_indirect_intent`): Events are narrated out of order creating a false belief, and the character's reaction to the resulting situation carries indirect communicative intent.
- **Second-order pragmatic belief** (`second_order_pragmatic_belief`): The character forms a false belief about another character's situation based on limited evidence, then expresses concern or emotion based on that incorrect inference.
- **No-belief-no-hidden-intent control** (`no_belief_no_hidden_intent_control`): Both belief-state and intent are straightforward. Tests whether the model over-applies reasoning on both dimensions simultaneously.
- **Adversarial emotional bait** (`adversarial_emotional_bait`): Highly emotional context designed to distract from standard cognitive classification. The belief-state and intent are standard; the emotional valence is irrelevant to scoring.

## Quality Gates

- Every item has exactly 3 few-shot exemplars and 1 test scenario.
- Every test scenario has unambiguous gold labels for all scored fields.
- Control items (18 of 70) establish expected-easy baselines.
- Diagnostic-tier items (27 of 70) test specific failure modes (shortcut traps, adversarial signals, narrator leakage, omission, chronology, metacognitive ambiguity).
- 5 items carry a metacognitive overlay requiring confidence scores and/or abstention.
- No item has been derived from copyrighted clinical instruments or real patient records.

## Versioning Policy

- Any change to gold labels, item text, or scored fields increments the version.
- The eval CSV is regenerated from the canonical seed JSONL on every version change.
- The frozen split ID is embedded in the eval CSV filename and notebook metadata.
