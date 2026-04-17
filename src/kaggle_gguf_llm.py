"""llama.cpp GGUF adapter for kaggle_benchmarks `.prompt()` tasks.

Profile weights under ``/kaggle/input`` (Kaggle Models) are preferred; Hugging
Face Hub is used when no local ``.gguf`` is resolved **or** when the mounted
file cannot be loaded (mmap / format / wheel mismatch on Kaggle).
"""

from __future__ import annotations

import os
import warnings
from typing import Any


class GgufKbenchLLM:
    """Minimal kbench-compatible LLM: ``.prompt(text, schema=...)`` -> str."""

    def __init__(self, llama: Any, *, name: str, max_new_tokens: int) -> None:
        self._llama = llama
        self.name = name
        self.max_new_tokens = max_new_tokens

    def prompt(
        self,
        message: str,
        schema: Any = str,
        **kwargs: Any,
    ) -> str:
        del kwargs, schema
        max_tokens = max(1, int(self.max_new_tokens))
        try:
            res = self._llama.create_chat_completion(
                messages=[{"role": "user", "content": message}],
                max_tokens=max_tokens,
            )
            choice = res["choices"][0]
            msg = choice.get("message") or {}
            text = msg.get("content") or ""
            return str(text).strip()
        except Exception:
            out = self._llama.create_completion(
                prompt=message,
                max_tokens=max_tokens,
                echo=False,
            )
            chunk = out.get("choices", [{}])[0]
            return str(chunk.get("text", "")).strip()


def _llama_base_kwargs() -> dict[str, Any]:
    """Tune with ``MIMAMORI_N_CTX`` (default 4096) and ``MIMAMORI_N_GPU_LAYERS`` (default -1)."""
    n_ctx = int(os.environ.get("MIMAMORI_N_CTX", "4096"))
    n_gpu = int(os.environ.get("MIMAMORI_N_GPU_LAYERS", "-1"))
    return {"n_gpu_layers": n_gpu, "verbose": False, "n_ctx": max(2048, n_ctx)}


def _load_llama_from_disk(model_path: str, common: dict[str, Any]) -> Any:
    """Try default mmap, then non-mmap (common failure mode under ``/kaggle/input``)."""
    from llama_cpp import Llama

    last: BaseException | None = None
    for extra in ({}, {"use_mmap": False, "use_mlock": False}):
        kw = {**common, **extra}
        try:
            return Llama(model_path=model_path, **kw)
        except (ValueError, OSError, RuntimeError) as exc:
            last = exc
            continue
    assert last is not None
    raise last


def load_gguf_kbench_llm(
    *,
    gguf_path: str | None,
    hf_repo_id: str,
    hf_gguf_filename: str,
    max_new_tokens: int = 1024,
    display_name: str,
) -> GgufKbenchLLM:
    """Load a GGUF model from disk or Hugging Face (second priority)."""
    try:
        from llama_cpp import Llama
    except ImportError as e:
        raise ImportError(
            "GGUF inference requires llama-cpp-python. "
            "On Kaggle: pip install -U llama-cpp-python"
        ) from e

    common = _llama_base_kwargs()
    llama: Any | None = None
    name = display_name

    if gguf_path and os.path.isfile(gguf_path):
        try:
            llama = _load_llama_from_disk(gguf_path, common)
            name = f"{display_name} [kaggle:{os.path.basename(gguf_path)}]"
        except (ValueError, OSError, RuntimeError) as exc:
            warnings.warn(
                f"Local GGUF load failed for {gguf_path!r}: {exc!s}. "
                f"Falling back to Hugging Face Hub ({hf_repo_id!r} / {hf_gguf_filename!r}).",
                stacklevel=2,
            )
            llama = None

    if llama is None:
        llama = Llama.from_pretrained(
            repo_id=hf_repo_id,
            filename=hf_gguf_filename,
            **common,
        )
        name = f"{display_name} [hf:{hf_repo_id}]"

    return GgufKbenchLLM(llama, name=name, max_new_tokens=max_new_tokens)
