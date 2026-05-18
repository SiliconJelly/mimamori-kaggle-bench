"""Offline retrieval utilities for the Kaggle demo notebook."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Iterable


TOKEN_RE = re.compile(r"[A-Za-z0-9_./%-]+")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_RE.findall(text)]


def load_jsonl(path: str | Path) -> list[dict]:
    path = Path(path)
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def _normalize_chunk(chunk: dict) -> dict:
    item = dict(chunk)
    chunk_id = item.get("chunk_id") or item.get("id")
    if chunk_id is not None:
        item["chunk_id"] = str(chunk_id)
        item.setdefault("id", str(chunk_id))
    item.setdefault("title", item.get("source", "Untitled evidence"))
    item.setdefault("source", "unknown")
    item.setdefault("text", item.get("context", ""))
    item.setdefault("tags", [])
    return item


def load_corpus(paths: str | Path | Iterable[str | Path]) -> list[dict]:
    chunks: list[dict] = []
    if isinstance(paths, (str, Path)):
        path = Path(paths)
        jsonl_paths = sorted(path.glob("*.jsonl")) if path.is_dir() else [path]
    else:
        jsonl_paths = []
        for value in paths:
            path = Path(value)
            jsonl_paths.extend(sorted(path.glob("*.jsonl")) if path.is_dir() else [path])
    for path in jsonl_paths:
        chunks.extend(_normalize_chunk(row) for row in load_jsonl(path))
    return chunks


class TinyRetriever:
    """TF-IDF style retriever that runs without network or model downloads."""

    def __init__(self, chunks: Iterable[dict]):
        self.chunks = [_normalize_chunk(chunk) for chunk in chunks]
        self.doc_tokens = [
            tokenize(" ".join([chunk.get("title", ""), chunk.get("text", ""), " ".join(chunk.get("tags", []))]))
            for chunk in self.chunks
        ]
        doc_count = len(self.doc_tokens) or 1
        dfs: Counter[str] = Counter()
        for tokens in self.doc_tokens:
            dfs.update(set(tokens))
        self.idf = {
            term: math.log((1 + doc_count) / (1 + df)) + 1
            for term, df in dfs.items()
        }

    def search(self, query: str, *, top_k: int = 4) -> list[dict]:
        query_terms = tokenize(query)
        query_counts = Counter(query_terms)
        scored: list[tuple[float, dict]] = []
        for chunk, tokens in zip(self.chunks, self.doc_tokens):
            counts = Counter(tokens)
            score = 0.0
            for term, q_count in query_counts.items():
                if term in counts:
                    score += q_count * counts[term] * self.idf.get(term, 1.0)
            if score:
                enriched = dict(chunk)
                enriched["retrieval_score"] = round(score, 4)
                scored.append((score, enriched))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [chunk for _, chunk in scored[:top_k]]
