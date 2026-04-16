"""Model registry for the clinical edge benchmark matrix.

This keeps notebook model selection declarative while preserving the existing
known-good loaders for Shisa and Rakuten mini. Larger models can be registered
for report completeness even when they require explicit local paths or custom
hardware.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Callable

from src.kaggle_rakuten_mini_llm import load_rakuten_mini_kbench_llm
from src.kaggle_shisa_llm import load_shisa_kbench_llm


@dataclass(frozen=True)
class ModelSpec:
    key: str
    label: str
    architecture: str
    edge_profile: str
    parameter_sort_key: float
    clinical_testing_priority: str
    loader_kind: str
    default_model_id: str = ""
    env_var: str = ""


MODEL_SPECS: list[ModelSpec] = [
    ModelSpec(
        key="rakuten_mini",
        label="Rakuten AI 2.0 mini",
        architecture="Dense",
        edge_profile="Native Edge / IoT",
        parameter_sort_key=1.5,
        clinical_testing_priority="Extreme VRAM constraint testing for emotional flatness.",
        loader_kind="rakuten_mini",
        default_model_id="Rakuten/RakutenAI-2.0-mini-instruct",
        env_var="RAKUTEN_MINI_LOCAL_DIR",
    ),
    ModelSpec(
        key="gemma_4_4b",
        label="Gemma 4 4B",
        architecture="Dense",
        edge_profile="Native Mobile",
        parameter_sort_key=4.0,
        clinical_testing_priority="Small-device baseline for balanced socio-cognitive reasoning.",
        loader_kind="generic",
        env_var="GEMMA4_4B_LOCAL_DIR",
    ),
    ModelSpec(
        key="bonsai_8b",
        label="Bonsai 8B",
        architecture="1-bit Quantized",
        edge_profile="Ultra-Low VRAM",
        parameter_sort_key=8.0,
        clinical_testing_priority="Tests whether extreme quantization breaks subtle semantic links.",
        loader_kind="generic",
        env_var="BONSAI_8B_LOCAL_DIR",
    ),
    ModelSpec(
        key="shisa",
        label="Shisa 2.1 8B",
        architecture="Dense",
        edge_profile="Localization Edge",
        parameter_sort_key=8.1,
        clinical_testing_priority="Japanese cultural alignment baseline for kuuki wo yomu.",
        loader_kind="shisa",
        default_model_id="shisa-ai/shisa-v2.1-qwen3-8b",
        env_var="SHISA_LOCAL_DIR",
    ),
    ModelSpec(
        key="gemma_4_moe",
        label="Gemma 4 (MoE)",
        architecture="MoE",
        edge_profile="High Throughput",
        parameter_sort_key=26.0,
        clinical_testing_priority="Global MoE baseline for routing vs affective fidelity.",
        loader_kind="generic",
        env_var="GEMMA4_MOE_LOCAL_DIR",
    ),
    ModelSpec(
        key="rakuten_47b",
        label="Rakuten AI 2.0 47B",
        architecture="MoE (8x7B)",
        edge_profile="Edge-Server (Clinic)",
        parameter_sort_key=47.0,
        clinical_testing_priority="Localized clinic-server reasoning and routing fidelity.",
        loader_kind="generic",
        env_var="RAKUTEN_47B_LOCAL_DIR",
    ),
]

MODEL_SPEC_MAP = {spec.key: spec for spec in MODEL_SPECS}


def benchmark_scoreboard() -> list[dict[str, Any]]:
    """Return registry metadata in ascending parameter order."""
    return [
        {
            "key": spec.key,
            "label": spec.label,
            "architecture": spec.architecture,
            "edge_profile": spec.edge_profile,
            "parameter_sort_key": spec.parameter_sort_key,
            "clinical_testing_priority": spec.clinical_testing_priority,
        }
        for spec in sorted(MODEL_SPECS, key=lambda s: s.parameter_sort_key)
    ]


def _generic_loader_factory(
    *,
    model_path: str | None,
    model_id: str | None,
    max_new_tokens: int,
) -> Callable[[], Any]:
    def _load() -> Any:
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as e:
            raise ImportError(
                "Generic model loading requires transformers and torch."
            ) from e

        path = model_path or model_id
        if not path:
            raise ValueError(
                "This registry entry requires an explicit local path or HF model id."
            )
        tok = AutoTokenizer.from_pretrained(path, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            path,
            torch_dtype=torch.bfloat16,
            device_map="auto",
            trust_remote_code=True,
        )

        class _GenericKbenchLLM:
            def __init__(self) -> None:
                self._model = model
                self._tokenizer = tok
                self.name = str(path)
                self.max_new_tokens = max_new_tokens

            def prompt(self, message: str, schema: Any = str, **kwargs: Any) -> str:
                del kwargs, schema
                messages = [{"role": "user", "content": message}]
                if hasattr(tok, "apply_chat_template"):
                    inputs = tok.apply_chat_template(
                        messages,
                        tokenize=True,
                        add_generation_prompt=True,
                        return_tensors="pt",
                    )
                else:
                    inputs = tok(message, return_tensors="pt")
                    inputs = inputs["input_ids"]
                device = next(model.parameters()).device
                if not isinstance(inputs, torch.Tensor):
                    inputs = torch.as_tensor(inputs)
                inputs = inputs.to(device)
                pad_id = getattr(tok, "pad_token_id", None) or getattr(
                    tok, "eos_token_id", None
                )
                with torch.inference_mode():
                    out = model.generate(
                        inputs,
                        max_new_tokens=self.max_new_tokens,
                        do_sample=False,
                        pad_token_id=pad_id,
                    )
                new_tokens = out[0, inputs.shape[-1] :]
                return tok.decode(new_tokens, skip_special_tokens=True)

        return _GenericKbenchLLM()

    return _load


def _attach_registry_metadata(llm: Any, spec: ModelSpec) -> Any:
    llm.registry_key = spec.key
    llm.model_label = spec.label
    llm.architecture = spec.architecture
    llm.edge_profile = spec.edge_profile
    llm.parameter_sort_key = spec.parameter_sort_key
    llm.clinical_testing_priority = spec.clinical_testing_priority
    return llm


def load_registry_model(
    key: str,
    *,
    local_model_path: str | None = None,
    max_new_tokens: int = 1024,
    override_model_id: str | None = None,
) -> Any:
    """Load a registry model and attach report metadata."""
    if key not in MODEL_SPEC_MAP:
        known = ", ".join(sorted(MODEL_SPEC_MAP))
        raise ValueError(f"Unknown model key '{key}'. Known keys: {known}")

    spec = MODEL_SPEC_MAP[key]
    env_path = os.environ.get(spec.env_var, "") if spec.env_var else ""
    resolved_path = local_model_path or env_path or None
    resolved_model_id = override_model_id or spec.default_model_id or None

    if spec.loader_kind == "shisa":
        llm = load_shisa_kbench_llm(
            model_id=resolved_model_id or spec.default_model_id,
            local_model_path=resolved_path,
            max_new_tokens=max_new_tokens,
        )
    elif spec.loader_kind == "rakuten_mini":
        llm = load_rakuten_mini_kbench_llm(
            model_id=resolved_model_id or spec.default_model_id,
            local_model_path=resolved_path,
            max_new_tokens=max_new_tokens,
        )
    else:
        llm = _generic_loader_factory(
            model_path=resolved_path,
            model_id=resolved_model_id,
            max_new_tokens=max_new_tokens,
        )()

    return _attach_registry_metadata(llm, spec)


def resolve_model_selection(
    model_mode: str,
    *,
    model_paths: dict[str, str | None] | None = None,
    max_new_tokens: int = 1024,
) -> list[Any]:
    """Load one or more registry models from a notebook-friendly selector."""
    model_paths = model_paths or {}

    if model_mode == "both":
        keys = ["shisa", "rakuten_mini"]
    elif model_mode == "edge_matrix":
        keys = [spec.key for spec in sorted(MODEL_SPECS, key=lambda s: s.parameter_sort_key)]
    else:
        keys = [model_mode]

    return [
        load_registry_model(
            key,
            local_model_path=model_paths.get(key),
            max_new_tokens=max_new_tokens,
        )
        for key in keys
    ]
