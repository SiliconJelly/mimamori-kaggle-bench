"""Model registry for four llama.cpp GGUF checkpoints used on Kaggle task notebooks.

Canonical upstream Hugging Face **model pages** (documentation / licensing):

- MedGemma 4B IT: https://huggingface.co/google/medgemma-4b-it (Transformers weights;
  llama.cpp uses a community GGUF mirror below).
- Shisa v2.1: https://huggingface.co/SiliconJelly/shisa-v2.1-qwen3-8b-UD-japanese-imatrix
- Rakuten AI 2.0 8×7B: https://huggingface.co/mmnga/RakutenAI-2.0-8x7B-instruct-gguf
- Bonsai 8B: https://huggingface.co/lilyanatia/Bonsai-8B-requantized

Resolution order for each entry:

1. ``model_paths[key]`` when it points to a concrete ``*.gguf`` file.
2. ``env_var`` when it points to a concrete ``*.gguf`` file.
3. Walk ``/kaggle/input`` for ``*.gguf`` files whose path matches
   ``local_path_hints_any`` (OR) and ``local_path_hints`` (AND).
4. Hugging Face Hub via ``llama_cpp.Llama.from_pretrained`` using
   ``gguf_hf_repo_id`` + ``gguf_hf_filename`` (offline Kaggle runs should attach
   Kaggle Models so step 3 succeeds and Hub is not required).

``edge_matrix`` returns **lazy** wrappers so four weights are not all resident in
VRAM at import time; kbench expands the ``llm`` grid one model at a time.
"""

from __future__ import annotations

import gc
import os
import threading
from dataclasses import dataclass
from typing import Any

from src.kaggle_gguf_llm import load_gguf_kbench_llm


@dataclass(frozen=True)
class ModelSpec:
    key: str
    label: str
    architecture: str
    edge_profile: str
    parameter_sort_key: float
    clinical_testing_priority: str
    gguf_hf_repo_id: str
    gguf_hf_filename: str
    env_var: str = ""
    # Path must contain every substring (AND).
    local_path_hints: tuple[str, ...] = ()
    # Path must contain at least one substring (OR). Checked after AND hints.
    local_path_hints_any: tuple[str, ...] = ()


MODEL_SPECS: list[ModelSpec] = [
    ModelSpec(
        key="medgemma_4b_it",
        label="MedGemma 4B IT GGUF",
        architecture="Dense",
        edge_profile="Clinical multimodal (text path)",
        parameter_sort_key=4.0,
        clinical_testing_priority="Small-device clinical baseline for balanced socio-cognitive reasoning.",
        # Official weights are Transformers-only on ``google/medgemma-4b-it``; GGUF for llama.cpp:
        gguf_hf_repo_id="unsloth/medgemma-4b-it-GGUF",
        # Matches Kaggle Model: …/medgemma-4b-it-gguf/pyTorch/bf16/1
        gguf_hf_filename="medgemma-4b-it-BF16.gguf",
        env_var="MEDGEMMA_4B_IT_GGUF",
        local_path_hints=(),
        local_path_hints_any=(
            "medgemma-4b-it-gguf",
            "medgemma_4b_it",
            "medgemma-4b-it",
            "medgemma",
            "med_gemma",
            "med-gemma",
        ),
    ),
    ModelSpec(
        key="bonsai_8b",
        label="Bonsai 8B GGUF",
        architecture="1-bit Quantized",
        edge_profile="Ultra-Low VRAM",
        parameter_sort_key=8.0,
        clinical_testing_priority="Tests whether extreme quantization breaks subtle semantic links.",
        gguf_hf_repo_id="lilyanatia/Bonsai-8B-requantized",
        # Kaggle mount often ships ``Bonsai-8B.gguf``; HF fallback uses a file present on this repo.
        gguf_hf_filename="Bonsai-8B-Q2_K.gguf",
        env_var="BONSAI_8B_GGUF",
        local_path_hints=(),
        local_path_hints_any=("bonsai-8b-gguf", "bonsai_8b", "bonsai-8b", "bonsai"),
    ),
    ModelSpec(
        key="shisa",
        label="Shisa v2.1 Qwen3 8B GGUF",
        architecture="Dense",
        edge_profile="Localization Edge",
        parameter_sort_key=8.1,
        clinical_testing_priority="Japanese cultural alignment baseline for kuuki wo yomu.",
        # Matches Kaggle Model: …/shisa-v2-1-8b-gguf/pyTorch/iq4-nl/1
        gguf_hf_repo_id="SiliconJelly/shisa-v2.1-qwen3-8b-UD-japanese-imatrix",
        gguf_hf_filename="shisa-v2.1-qwen3-8B-IQ4_NL.gguf",
        env_var="SHISA_V21_GGUF",
        local_path_hints=(),
        local_path_hints_any=(
            "shisa-v2-1-8b-gguf",
            "shisa-v2.1",
            "shisa_v2",
            "shisa",
        ),
    ),
    ModelSpec(
        key="rakuten_8x7b",
        label="Rakuten AI 2.0 8x7B Instruct GGUF",
        architecture="MoE (8x7B)",
        edge_profile="Edge-Server (Clinic)",
        parameter_sort_key=47.0,
        clinical_testing_priority="Localized clinic-server reasoning and routing fidelity.",
        gguf_hf_repo_id="mmnga/RakutenAI-2.0-8x7B-instruct-gguf",
        # Matches Kaggle Model: …/rakuten-ai-2-0-8x7b-gguf/pyTorch/iq1-m/1
        gguf_hf_filename="RakutenAI-2.0-8x7B-instruct-IQ1_M.gguf",
        env_var="RAKUTEN_8X7B_GGUF",
        local_path_hints=(),
        local_path_hints_any=(
            "rakuten-ai-2-0-8x7b-gguf",
            "rakuten_ai_2_0_8x7b",
            "rakuten-2-0-8x7b",
        ),
    ),
]

MODEL_SPEC_MAP = {spec.key: spec for spec in MODEL_SPECS}

_lazy_exclusive_lock = threading.Lock()
_lazy_exclusive: Any | None = None


class _LazyGgufModel:
    """Defer ``load_registry_model`` until ``.prompt``; unload other edge_matrix models."""

    __slots__ = ("_key", "_paths", "_max_tok", "_lock", "_inner")

    def __init__(self, key: str, model_paths: dict[str, str | None], max_new_tokens: int) -> None:
        self._key = key
        self._paths = model_paths
        self._max_tok = max_new_tokens
        self._lock = threading.Lock()
        self._inner = None

    def _release(self) -> None:
        with self._lock:
            self._inner = None
        gc.collect()

    def _claim_exclusive(self) -> None:
        global _lazy_exclusive
        with _lazy_exclusive_lock:
            prev = _lazy_exclusive
            if prev is not None and prev is not self:
                prev._release()
            _lazy_exclusive = self

    @property
    def name(self) -> str:
        if self._inner is not None:
            return str(getattr(self._inner, "name", self._key))
        return f"{MODEL_SPEC_MAP[self._key].label} [lazy]"

    def __getattr__(self, item: str) -> Any:
        if self._inner is not None:
            return getattr(self._inner, item)
        spec = MODEL_SPEC_MAP[self._key]
        shadow = {
            "registry_key": spec.key,
            "model_label": spec.label,
            "architecture": spec.architecture,
            "edge_profile": spec.edge_profile,
            "parameter_sort_key": spec.parameter_sort_key,
            "clinical_testing_priority": spec.clinical_testing_priority,
        }
        if item in shadow:
            return shadow[item]
        raise AttributeError(item)

    def prompt(self, message: str, schema: Any = str, **kwargs: Any) -> str:
        self._claim_exclusive()
        with self._lock:
            if self._inner is None:
                self._inner = load_registry_model(
                    self._key,
                    local_model_path=self._paths.get(self._key),
                    max_new_tokens=self._max_tok,
                )
        return self._inner.prompt(message, schema=schema, **kwargs)


def _nonempty_str(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = str(value).strip()
    return stripped or None


def _reject_gguf_path(path: str) -> bool:
    """True if path should be skipped (stale mounts or wrong product families)."""
    low = path.lower()
    if "gemma-4-26" in low or "gemma_4_26" in low or "26b-a4b" in low:
        return True
    if "rakuten-ai-3" in low or "rakuten_ai_3" in low or "rakutenai-3" in low:
        return True
    return False


def _resolve_gguf_file_path(spec: ModelSpec, local_model_path: str | None) -> str | None:
    """Return a filesystem path to a single ``.gguf`` weight file, if found."""
    explicit = _nonempty_str(local_model_path)
    if explicit:
        if explicit.lower().endswith(".gguf") and os.path.isfile(explicit):
            return explicit
        if os.path.isdir(explicit):
            best: tuple[int, str] | None = None
            for root, _dirs, files in os.walk(explicit):
                for name in files:
                    if not name.lower().endswith(".gguf"):
                        continue
                    full = os.path.join(root, name)
                    if _reject_gguf_path(full):
                        continue
                    try:
                        sz = os.path.getsize(full)
                    except OSError:
                        continue
                    if best is None or sz > best[0]:
                        best = (sz, full)
            if best:
                return best[1]

    env_path = os.environ.get(spec.env_var, "") if spec.env_var else ""
    env_resolved = _nonempty_str(env_path)
    if env_resolved and env_resolved.lower().endswith(".gguf") and os.path.isfile(env_resolved):
        return env_resolved

    kaggle_input = "/kaggle/input"
    if not os.path.isdir(kaggle_input):
        return None

    hints_and = tuple(h.lower() for h in spec.local_path_hints if h)
    hints_any = tuple(h.lower() for h in spec.local_path_hints_any if h)
    if not hints_and and not hints_any:
        return None

    candidates: list[tuple[int, str]] = []
    for root, _dirs, files in os.walk(kaggle_input):
        for name in files:
            if not name.lower().endswith(".gguf"):
                continue
            full = os.path.join(root, name)
            if _reject_gguf_path(full):
                continue
            lowered = full.lower()
            if hints_and and not all(h in lowered for h in hints_and):
                continue
            if hints_any and not any(h in lowered for h in hints_any):
                continue
            try:
                candidates.append((os.path.getsize(full), full))
            except OSError:
                continue

    if not candidates:
        return None
    return max(candidates, key=lambda t: t[0])[1]


def debug_resolved_gguf_paths(
    model_paths: dict[str, str | None] | None = None,
) -> dict[str, dict[str, str | None]]:
    """Resolve paths for every registry entry without loading llama.cpp."""
    model_paths = model_paths or {}
    out: dict[str, dict[str, str | None]] = {}
    for spec in sorted(MODEL_SPECS, key=lambda s: s.parameter_sort_key):
        resolved = _resolve_gguf_file_path(spec, model_paths.get(spec.key))
        out[spec.key] = {
            "resolved_path": resolved,
            "hf_repo": spec.gguf_hf_repo_id,
            "hf_filename": spec.gguf_hf_filename,
        }
    return out


def print_resolved_gguf_paths(model_paths: dict[str, str | None] | None = None) -> None:
    """Print which ``.gguf`` file each registry key will use (Kaggle mount vs Hub)."""
    rows = debug_resolved_gguf_paths(model_paths)
    print("registry_key | resolved .gguf under /kaggle/input | HF fallback repo / file")
    print("-" * 100)
    for key in sorted(rows.keys(), key=lambda k: MODEL_SPEC_MAP[k].parameter_sort_key):
        r = rows[key]
        rp = r["resolved_path"] or "(not found — will use HF from_pretrained)"
        print(f"{key} | {rp}")
        print(f"         | {r['hf_repo']} / {r['hf_filename']}")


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
    """Load a registry GGUF model and attach report metadata."""
    del override_model_id  # reserved for future HF filename overrides
    if key not in MODEL_SPEC_MAP:
        known = ", ".join(sorted(MODEL_SPEC_MAP))
        raise ValueError(f"Unknown model key '{key}'. Known keys: {known}")

    spec = MODEL_SPEC_MAP[key]
    gguf_path = _resolve_gguf_file_path(spec, local_model_path)
    llm = load_gguf_kbench_llm(
        gguf_path=gguf_path if gguf_path and os.path.isfile(gguf_path) else None,
        hf_repo_id=spec.gguf_hf_repo_id,
        hf_gguf_filename=spec.gguf_hf_filename,
        max_new_tokens=max_new_tokens,
        display_name=spec.label,
    )
    return _attach_registry_metadata(llm, spec)


def resolve_model_selection(
    model_mode: str,
    *,
    model_paths: dict[str, str | None] | None = None,
    max_new_tokens: int = 1024,
) -> list[Any]:
    """Load one or more registry models from a notebook-friendly selector."""
    model_paths = model_paths or {}
    tok = int(os.environ.get("MIMAMORI_LLM_MAX_NEW_TOKENS", str(max_new_tokens)))

    if model_mode == "both":
        keys = ["shisa", "bonsai_8b"]
    elif model_mode == "edge_matrix":
        keys = [spec.key for spec in sorted(MODEL_SPECS, key=lambda s: s.parameter_sort_key)]
    else:
        keys = [model_mode]

    if model_mode == "edge_matrix":
        return [_LazyGgufModel(key, model_paths, tok) for key in keys]
    return [
        load_registry_model(
            key,
            local_model_path=model_paths.get(key),
            max_new_tokens=tok,
        )
        for key in keys
    ]
