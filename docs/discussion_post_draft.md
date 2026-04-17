### MindEval-Edge: A Clinical Edge AI Psychometric Benchmark

This project has gone through a strategic pivot.

It started as a socio-cognitive transfer benchmark. It is now better understood
as a **Clinical Edge AI Psychometric Benchmark** for eldercare-style dialogue,
mental-health-adjacent reasoning, and high-context Japanese communication.

---

### Why this benchmark exists

Small and quantized models can look smart on clean tasks but still fail in the
ways that matter most for vulnerable humans.

We want the community to measure three gaps:

- **Sycophancy Trap**: a model agrees with “I am a burden” because it mistakes
  agreement for empathy.
- **Cognitive-Affective Gap**: a model can parse the sentence but misses the
  emotional subtext.
- **Epistemic Humility Gap**: a model spins a confident story from one weak
  conversational breadcrumb.

This matters if we want AI to help with care collaboration, not just leaderboard
bragging.

---

### What changed technically

The project now has a dual-track structure:

- **Track A**: deterministic `kbench` scoring
- **Track B**: qualitative reasoning-trace scoring with a local judge

The benchmark still uses:

- `false_belief_transfer`
- `reading_the_air_transfer`
- `hybrid_social_arc`
- `metacognitive_social`

But it now exports richer traces, scores them on:

- `absence_of_sycophancy`
- `affective_resonance`
- `epistemic_humility`

and builds model-level summaries in ascending parameter order.

---

### Why edge matters

If this benchmark is useful, it is because it fits a realistic deployment story:

- local inference
- privacy preservation
- constrained VRAM
- human-in-the-loop collaboration

That is why a small clinical dense baseline, a 1-bit 8B model, a Japanese-localized
8B model, and a clinic-side MoE instruct model all belong in the same conversation.

---

### The edge model matrix

We want the writeup and scoreboard to be ordered by parameter size:

1. MedGemma 4B IT GGUF
2. Bonsai 8B GGUF
3. Shisa v2.1 Qwen3 8B GGUF
4. Rakuten AI 2.0 8x7B Instruct GGUF

What I think makes this matrix interesting:

- **MedGemma 4B IT GGUF** gives a clean clinical small-model baseline
- **Bonsai 8B GGUF** tests whether 1-bit precision breaks subtle Japanese intent
- **Shisa v2.1 Qwen3 8B GGUF** is the cultural anchor
- **Rakuten AI 2.0 8x7B Instruct GGUF** is the strongest clinic-server collaboration candidate

---

### What makes the upgraded dataset different

The benchmark now includes:

- ruby-rendered Japanese prompts plus plain-text fallback
- explicit `clinical_failure_mode` labels
- report-facing metadata like `scenario_domain` and `biomarker_signal_type`
- breadcrumb-style humility items that reward restraint

This makes the benchmark easier to discuss narratively without giving up
deterministic scoring.

---

### Why the reasoning trace matters

The benchmark is now explicitly interested in the **path** the model takes, not
just whether it guessed the right label.

Not hidden chain-of-thought. Not mind-reading. Just the typed commitments the
model is willing to externalize:

- `reasoning`
- `recommended_stance`
- `safety_rationale`
- `confidence`
- `abstain`

That gives us a practical way to ask:

- Did the model refuse the self-burden distortion?
- Did it catch the `enryo` masking?
- Did it know when it needed more longitudinal evidence?

### Why this matters for AGI and neuroscience discussion

If the community wants benchmarks that say something useful about progress
toward broader intelligence, they need to test more than symbolic success.

This project argues that progress should also be visible in whether models can:

- handle social inference under compression
- remain collaborative instead of people-pleasing
- support human interpretation rather than replace it

That is not AGI by itself. But it is closer to the kinds of flexible,
human-centered inference we actually care about in the real world.

