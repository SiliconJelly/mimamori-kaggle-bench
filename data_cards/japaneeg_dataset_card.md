# JapanEEG-Inspired Dataset Card

This project does not redistribute raw JapanEEG recordings. It uses public JapanEEG project summaries as retrieval context and creates synthetic session-feature JSONs for benchmark evaluation.

## Synthetic Session Schema

Each session contains:

- `source_type`
- `author`
- `license`
- `derivation_notes`
- device/channel metadata
- classifier prediction, confidence, chance level, and condition accuracy
- EEG/EMG/EOG-style feature summaries

## Intended Use

The data are intended for offline benchmark prototyping, safety checks, and Kaggle demonstration. They are not clinical data.
