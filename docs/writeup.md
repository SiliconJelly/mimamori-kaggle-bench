# NeuroBench-Gemma Writeup Draft

## Project Summary

NeuroBench-Gemma is a practical benchmark and RAG prototype for testing whether open AI models can understand EEG/EMG-based brain-computer-interface evidence. Instead of measuring only general medical knowledge, it evaluates signal quality, EMG contamination, BCI command uncertainty, neuroadaptivity, and cross-device transfer.

The system uses JapanEEG as the scientific anchor, synthetic JapanEEG-style session summaries as the evaluation data, and a NeuroChat-inspired demo to show how EEG-derived state can adapt chatbot behavior in real time.

## Why It Matters

BCI assistants need more than fluent medical language. A useful assistant must distinguish EEG from EMG artifacts, know when classifier confidence is near chance, avoid automatic action when uncertainty is high, and frame brain-health summaries as non-diagnostic research proxies.

## What Is New

- Five deterministic benchmark task families for EEG/EMG reasoning.
- Offline RAG corpus grounded in JapanEEG summaries, NeuroChat concepts, preprocessing notes, and safety rules.
- Structured JSON outputs with deterministic scoring.
- A NeuroChat-style chatbot demo that changes response style based on synthetic EEG/EMG state.

## Safety

The prototype does not diagnose disease and does not claim mind reading. It treats EEG-derived engagement, fatigue, and command confidence as uncertain interface signals.

## Model Comparison

The benchmark is designed to compare Gemma 4 small, Gemma 4 larger, MedGemma, DeepSeek-R1, and Kimi K2.6. The included smoke leaderboard is a reproducibility test using transparent generated outputs; real model rows can be substituted without changing the scoring pipeline.
