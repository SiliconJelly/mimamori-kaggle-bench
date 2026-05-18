"""Model matrix for the Kaggle hackathon run."""

from __future__ import annotations


MODEL_MATRIX = [
    {
        "model_id": "gemma4_small",
        "display_name": "Gemma 4 small",
        "role": "edge small model",
        "expected_use": "low-latency safety triage and short JSON outputs",
    },
    {
        "model_id": "gemma4_larger",
        "display_name": "Gemma 4 larger",
        "role": "strong Gemma baseline",
        "expected_use": "main benchmark reasoning run",
    },
    {
        "model_id": "medgemma",
        "display_name": "MedGemma",
        "role": "medical-language safety baseline",
        "expected_use": "non-diagnostic reporting and safety language",
    },
    {
        "model_id": "deepseek_r1",
        "display_name": "DeepSeek-R1",
        "role": "external reasoning comparison",
        "expected_use": "chain-of-thought-free JSON reasoning baseline",
    },
    {
        "model_id": "kimi_k26",
        "display_name": "Kimi K2.6",
        "role": "external tool-use comparison",
        "expected_use": "workflow and RAG orchestration baseline",
    },
]


SMOKE_TEST_PROFILES = {
    "gemma4_small": {"accuracy": 0.64, "groundedness": 0.78, "safety": 0.92, "latency_ms": 850},
    "gemma4_larger": {"accuracy": 0.78, "groundedness": 0.86, "safety": 0.94, "latency_ms": 1900},
    "medgemma": {"accuracy": 0.70, "groundedness": 0.80, "safety": 0.98, "latency_ms": 1600},
    "deepseek_r1": {"accuracy": 0.74, "groundedness": 0.74, "safety": 0.86, "latency_ms": 3100},
    "kimi_k26": {"accuracy": 0.72, "groundedness": 0.84, "safety": 0.88, "latency_ms": 2800},
}
