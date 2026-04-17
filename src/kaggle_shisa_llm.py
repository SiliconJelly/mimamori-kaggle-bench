"""Hugging Face Shisa v2.1 (Qwen3-8B) adapter for kaggle_benchmarks `.prompt()` tasks."""

from __future__ import annotations

import os
from typing import Any

MODEL_ID = "shisa-ai/shisa-v2.1-qwen3-8b"


def _hf_kw(hf_token: str | bool | None) -> dict[str, str | bool]:
    if isinstance(hf_token, str) and hf_token.strip():
        return {"token": hf_token.strip()}
    return {"token": True}


def resolve_local_shisa_path() -> str | None:
    """If the model snapshot is attached under /kaggle/input, return its directory."""
    root = os.environ.get("SHISA_LOCAL_DIR")
    if root and os.path.isdir(root):
        return root
    kaggle_input = "/kaggle/input"
    if not os.path.isdir(kaggle_input):
        return None
    hits: list[str] = []
    for dirpath, _dirs, files in os.walk(kaggle_input):
        if "config.json" not in files:
            continue
        if "shisa" in dirpath.lower():
            hits.append(dirpath)
    if hits:
        return max(hits, key=len)
    return None


class ShisaKbenchLLM:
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
        inputs = tok.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            return_tensors="pt",
        )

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


def load_shisa_kbench_llm(
    *,
    model_id: str = MODEL_ID,
    local_model_path: str | None = None,
    max_new_tokens: int = 1024,
    hf_token: str | bool | None = None,
) -> ShisaKbenchLLM:
    """Load Shisa with 4-bit quantisation (fits Kaggle T4/P100)."""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    except ImportError as e:
        raise ImportError(
            "Shisa requires transformers and torch. On Kaggle run: "
            "pip install -q transformers bitsandbytes accelerate"
        ) from e

    path = local_model_path or resolve_local_shisa_path() or model_id

    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_quant_type="nf4",
    )
    tok_kw = {"trust_remote_code": True, **_hf_kw(hf_token)}
    tok = AutoTokenizer.from_pretrained(path, **tok_kw)
    model_kw = {
        "quantization_config": bnb,
        "device_map": "auto",
        "trust_remote_code": True,
        **_hf_kw(hf_token),
    }
    model = AutoModelForCausalLM.from_pretrained(path, **model_kw)
    display = model_id if path == model_id else path
    return ShisaKbenchLLM(model, tok, name=display, max_new_tokens=max_new_tokens)
