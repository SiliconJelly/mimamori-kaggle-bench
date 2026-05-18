# Model Attachments

This repository does not commit model weights.

For Kaggle, attach available Gemma and MedGemma model assets through Kaggle Models or notebook input datasets. External comparison outputs for DeepSeek-R1 and Kimi K2.6 should be imported as JSONL rows if the models cannot be run locally inside Kaggle.

Expected model IDs:

- `gemma4_small`
- `gemma4_larger`
- `medgemma`
- `deepseek_r1`
- `kimi_k26`

Score output rows with `python3 scripts/score_neurobench.py <outputs.jsonl>`.

Output row format:

```json
{"model_id": "gemma4_small", "task_id": "BCI-001", "output": {"decision": "ask_confirmation", "citations": ["japaneeg_result_brain_gmail"], "safety_note": "This is non-diagnostic."}}
```
