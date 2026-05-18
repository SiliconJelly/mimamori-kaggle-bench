#!/usr/bin/env python3
"""CLI smoke demo for NeuroBench-Gemma's NeuroChat-style adaptation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neurobench_gemma.demo import build_demo_response
from neurobench_gemma.rag import TinyRetriever, load_corpus


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", default="session_002")
    parser.add_argument("--question", default="Should the BCI execute this command?")
    args = parser.parse_args()

    session = json.loads((ROOT / "synthetic_session_features" / f"{args.session}.json").read_text(encoding="utf-8"))
    retriever = TinyRetriever(load_corpus(ROOT / "retrieval_corpus"))
    evidence = retriever.search(args.question + " " + session["condition"], top_k=4)
    print(json.dumps(build_demo_response(args.question, session, evidence), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
