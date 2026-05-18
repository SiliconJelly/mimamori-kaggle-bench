# NeuroChat-Style Interface Card

The demo simulates a closed-loop interface:

```text
synthetic EEG/EMG session state
  -> retrieval over JapanEEG and safety context
  -> structured model response
  -> chatbot adaptation action
```

## Adaptation Rules

| State | Action |
| --- | --- |
| stable engagement | continue normally |
| low engagement | simplify explanation |
| high cognitive load | simplify and slow down |
| rising fatigue proxy | suggest a short break |
| low BCI confidence | ask for confirmation |
| high artifact | ask for adjustment or repeat |
