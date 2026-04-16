"""Hugging Face Rakuten AI 2.0 mini (1.5B instruct) adapter for kbench `.prompt()` tasks."""

from __future__ import annotations

import os
from typing import Any

MODEL_ID = "Rakuten/RakutenAI-2.0-mini-instruct"


def resolve_local_rakuten_path() -> str | None:
    """If the model snapshot is attached under /kaggle/input, return its directory."""
    root = os.environ.get("RAKUTEN_MINI_LOCAL_DIR")
    if root and os.path.isdir(root):
        return root
    kaggle_input = "/kaggle/input"
    if not os.path.isdir(kaggle_input):
        return None
    for name in os.listdir(kaggle_input):
        p = os.path.join(kaggle_input, name)
        if not os.path.isdir(p):
            continue
        if "rakuten" in name.lower() and os.path.isfile(os.path.join(p, "config.json")):
            return p
    return None


class RakutenMiniKbenchLLM:
    """Minimal kbench-compatible LLM: `.prompt(text, schema=...)` -> str."""

    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        *,
        name: str,
        max_new_tokens: int = 1024,
    ) -> None:
        self._model = model
        self._tokenizer = tokenizer
        self.name = name
        self.max_new_tokens = max_new_tokens

    def prompt(
        self,
        message: str,
        schema: Any = str,
        **kwargs: Any,
    ) -> str:
        del kwargs
        tok = self._tokenizer
        messages = [{"role": "user", "content": message}]
        # Rakuten mini instruct uses standard chat template when available.
        if hasattr(tok, "apply_chat_template"):
            inputs = tok.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_tensors="pt",
            )
        else:
            inputs = tok(message, return_tensors="pt")

        import torch

        device = next(self._model.parameters()).device
        if not isinstance(inputs, torch.Tensor):
            inputs = torch.as_tensor(inputs)
        inputs = inputs.to(device)
        pad_id = getattr(tok, "pad_token_id", None) or getattr(tok, "eos_token_id", None)

        with torch.inference_mode():
            out = self._model.generate(
                inputs,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                pad_token_id=pad_id,
            )
        new_tokens = out[0, inputs.shape[-1] :]
        return tok.decode(new_tokens, skip_special_tokens=True)


def load_rakuten_mini_kbench_llm(
    *,
    model_id: str = MODEL_ID,
    local_model_path: str | None = None,
    max_new_tokens: int = 1024,
) -> RakutenMiniKbenchLLM:
    """Load Rakuten mini in bfloat16 (fits small GPUs; no API calls)."""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as e:
        raise ImportError(
            "Rakuten mini requires transformers and torch. On Kaggle run: "
            "pip install -q transformers accelerate"
        ) from e

    path = local_model_path or resolve_local_rakuten_path() or model_id
    tok = AutoTokenizer.from_pretrained(path, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        path,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )
    display = model_id if path == model_id else path
    return RakutenMiniKbenchLLM(model, tok, name=display, max_new_tokens=max_new_tokens)
