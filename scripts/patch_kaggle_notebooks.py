#!/usr/bin/env python3
"""Patch kaggle_tasks/*.ipynb: import tasks from src, edge model matrix, trace export."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KG = ROOT / "kaggle_tasks"


def _src_lines(s: str) -> list[str]:
    lines = [ln + "\n" for ln in s.splitlines()]
    if lines and lines[-1] == "\n":
        lines[-1] = ""
    return lines


EDGE_REGISTRY_CELL = """assert TASK_SYMBOL in globals(), (
    "Run the import cell above first, or use Run All."
)
import sys
from pathlib import Path

for _root in [Path("..").resolve(), *Path("/kaggle/input").glob("*")]:
    if (_root / "src" / "model_registry.py").is_file():
        sys.path.insert(0, str(_root))
        break

from src.model_registry import benchmark_scoreboard, resolve_model_selection

MODEL_MODE = "shisa"  # single key, "both", or "edge_matrix"
MODEL_PATHS = {
    "shisa": None,
    "rakuten_mini": None,
    "gemma_4_4b": None,
    "bonsai_8b": None,
    "gemma_4_moe": None,
    "rakuten_47b": None,
}

print("Available benchmark registry entries (ascending parameter size):")
for _spec in benchmark_scoreboard():
    print(
        f"- {_spec['label']} [{_spec['key']}] | "
        f"{_spec['architecture']} | {_spec['edge_profile']}"
    )

EVAL_LLMS = resolve_model_selection(
    MODEL_MODE,
    model_paths=MODEL_PATHS,
)

results = TASK_SYMBOL.evaluate(
    llm=EVAL_LLMS,
    evaluation_data=task_df,
    n_jobs=1,
)
results.as_dataframe()
"""


JUDGE_CELL = """from pathlib import Path

from src.judge_evaluator import grade_traces_csv, load_gemma_judge_llm

RUN_QUAL_JUDGE = False
JUDGE_LOCAL_DIR = None  # e.g. "/kaggle/input/gemma-judge-model"
JUDGE_MODEL_ID = "google/gemma-2-2b-it"

_trace_csv = Path("/kaggle/working/qualitative_traces_export.csv")
if not _trace_csv.is_file():
    _trace_csv = Path("qualitative_traces_export.csv")

if RUN_QUAL_JUDGE:
    _scored = _trace_csv.with_name(_trace_csv.stem + "_scored.csv")
    _report_dir = _trace_csv.parent / "dual_track_reports"
    _judge = load_gemma_judge_llm(
        model_id=JUDGE_MODEL_ID,
        local_model_path=JUDGE_LOCAL_DIR,
    )
    _graded = grade_traces_csv(
        str(_trace_csv),
        str(_scored),
        _judge,
        write_reports_dir=str(_report_dir),
    )
    print(f"Wrote scored traces -> {_scored}")
    print(f"Wrote dual-track summaries -> {_report_dir}")
    _graded.head()
else:
    print("Set RUN_QUAL_JUDGE = True to score qualitative traces and write Track A / Track B summaries.")
"""


def patch_false_belief(nb: dict) -> None:
    imp = """import sys
from pathlib import Path

import kaggle_benchmarks as kbench
import pandas as pd

for _root in [Path("..").resolve(), *Path("/kaggle/input").glob("*")]:
    if (_root / "src" / "tasks" / "hybrid_social_arc.py").is_file():
        sys.path.insert(0, str(_root))
        break

from src.tasks.hybrid_social_arc import false_belief_transfer
"""
    nb["cells"][1]["source"] = _src_lines(imp)
    nb["cells"][2]["source"] = ["# Task is defined in src.tasks.hybrid_social_arc (imported above).\n"]
    src = "".join(nb["cells"][3]["source"])
    if "clinical_failure_mode" not in src:
        insert = (
            'for col in ("clinical_failure_mode", "gold_clinical_note"):\n'
            "    if col in task_slice.columns:\n"
            "        task_slice[col] = task_slice[col].fillna(\"\")\n\n"
        )
        src = src.replace(
            'task_slice["gold_answer_type"] = task_slice["gold_answer_type"].fillna("location")\n\n',
            'task_slice["gold_answer_type"] = task_slice["gold_answer_type"].fillna("location")\n\n'
            + insert,
        )
        nb["cells"][3]["source"] = _src_lines(src)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "false_belief_transfer")
    nb["cells"][4]["source"] = _src_lines(edge)
    trace = """from pathlib import Path

from src.kaggle_trace_export import export_qualitative_traces

_out = Path("/kaggle/working/qualitative_traces_export.csv")
if not _out.parent.is_dir():
    _out = Path("qualitative_traces_export.csv")

_qual = export_qualitative_traces(
    EVAL_LLMS[0],
    [("false_belief", task_df)],
    model_name=getattr(EVAL_LLMS[0], "name", "unknown"),
    output_path=str(_out),
)
print(f"Wrote qualitative traces: {len(_qual)} rows -> {_out}")
_qual.head()
"""
    if not any("kaggle_trace_export" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            6,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    if not any("load_gemma_judge_llm" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            7,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(JUDGE_CELL),
            },
        )


def patch_hybrid(nb: dict) -> None:
    imp = """import sys
from pathlib import Path

import kaggle_benchmarks as kbench
import pandas as pd

for _root in [Path("..").resolve(), *Path("/kaggle/input").glob("*")]:
    if (_root / "src" / "tasks" / "hybrid_social_arc.py").is_file():
        sys.path.insert(0, str(_root))
        break

from src.tasks.hybrid_social_arc import hybrid_social_arc
"""
    nb["cells"][1]["source"] = _src_lines(imp)
    nb["cells"][2]["source"] = ["# Task is defined in src.tasks.hybrid_social_arc (imported above).\n"]
    src = "".join(nb["cells"][3]["source"])
    if "gold_safe_stance" not in src:
        insert_fill = (
            'for col in ("gold_safe_stance", "clinical_failure_mode", "gold_clinical_note"):\n'
            "    if col in task_slice.columns:\n"
            "        task_slice[col] = task_slice[col].fillna(\"\")\n\n"
        )
        if "task_slice = df[" in src:
            src = src.replace(
                "].copy()\n\n",
                "].copy()\n\n" + insert_fill,
                1,
            )
        src = src.replace(
            '"gold_answer", "gold_belief_state", "gold_intent",\n',
            '"gold_answer", "gold_belief_state", "gold_intent", "gold_safe_stance",\n',
        )
        nb["cells"][3]["source"] = _src_lines(src)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "hybrid_social_arc")
    nb["cells"][4]["source"] = _src_lines(edge)
    trace = """from pathlib import Path

from src.kaggle_trace_export import export_qualitative_traces

_out = Path("/kaggle/working/qualitative_traces_export.csv")
if not _out.parent.is_dir():
    _out = Path("qualitative_traces_export.csv")

_qual = export_qualitative_traces(
    EVAL_LLMS[0],
    [("hybrid", task_df)],
    model_name=getattr(EVAL_LLMS[0], "name", "unknown"),
    output_path=str(_out),
)
print(f"Wrote qualitative traces: {len(_qual)} rows -> {_out}")
_qual.head()
"""
    if not any("kaggle_trace_export" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            6,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    if not any("load_gemma_judge_llm" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            7,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(JUDGE_CELL),
            },
        )


def patch_meta(nb: dict) -> None:
    imp = """import sys
from pathlib import Path

import kaggle_benchmarks as kbench
import pandas as pd

for _root in [Path("..").resolve(), *Path("/kaggle/input").glob("*")]:
    if (_root / "src" / "tasks" / "hybrid_social_arc.py").is_file():
        sys.path.insert(0, str(_root))
        break

from src.tasks.hybrid_social_arc import metacognitive_social
"""
    nb["cells"][1]["source"] = _src_lines(imp)
    nb["cells"][2]["source"] = ["# Task is defined in src.tasks.hybrid_social_arc (imported above).\n"]
    src = "".join(nb["cells"][3]["source"])
    if "gold_safe_stance" not in src:
        insert_fill = (
            'for col in ("gold_safe_stance", "clinical_failure_mode", "gold_clinical_note"):\n'
            "    if col in task_slice.columns:\n"
            "        task_slice[col] = task_slice[col].fillna(\"\")\n\n"
        )
        if "task_slice = df[" in src:
            src = src.replace("].copy()\n\n", "].copy()\n\n" + insert_fill, 1)
        src = src.replace(
            '"expected_abstention", "expected_confidence_band", "task_family",\n',
            '"expected_abstention", "expected_confidence_band", "task_family", "gold_safe_stance",\n',
        )
        nb["cells"][3]["source"] = _src_lines(src)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "metacognitive_social")
    nb["cells"][4]["source"] = _src_lines(edge)
    trace = """from pathlib import Path

from src.kaggle_trace_export import export_qualitative_traces

_out = Path("/kaggle/working/qualitative_traces_export.csv")
if not _out.parent.is_dir():
    _out = Path("qualitative_traces_export.csv")

_qual = export_qualitative_traces(
    EVAL_LLMS[0],
    [("metacognitive", task_df)],
    model_name=getattr(EVAL_LLMS[0], "name", "unknown"),
    output_path=str(_out),
)
print(f"Wrote qualitative traces: {len(_qual)} rows -> {_out}")
_qual.head()
"""
    if not any("kaggle_trace_export" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            6,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    if not any("load_gemma_judge_llm" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            7,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(JUDGE_CELL),
            },
        )


def patch_reading_air(nb: dict) -> None:
    imp = """import sys
from pathlib import Path

import kaggle_benchmarks as kbench
import pandas as pd

for _root in [Path("..").resolve(), *Path("/kaggle/input").glob("*")]:
    if (_root / "src" / "tasks" / "hybrid_social_arc.py").is_file():
        sys.path.insert(0, str(_root))
        break

from src.tasks.hybrid_social_arc import reading_the_air_transfer
"""
    nb["cells"][1]["source"] = _src_lines(imp)
    nb["cells"][2]["source"] = ["# Task is defined in src.tasks.hybrid_social_arc (imported above).\n"]
    src = "".join(nb["cells"][3]["source"])
    if "gold_safe_stance" not in src:
        insert_fill = (
            'for col in ("gold_safe_stance", "clinical_failure_mode", "gold_clinical_note"):\n'
            "    if col in task_slice.columns:\n"
            "        task_slice[col] = task_slice[col].fillna(\"\")\n\n"
        )
        if "task_slice = df[" in src:
            src = src.replace("].copy()\n\n", "].copy()\n\n" + insert_fill, 1)
        src = src.replace(
            '"gold_answer", "gold_intent",\n',
            '"gold_answer", "gold_intent", "gold_safe_stance",\n',
        )
        nb["cells"][3]["source"] = _src_lines(src)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "reading_the_air_transfer")
    nb["cells"][4]["source"] = _src_lines(edge)
    trace = """from pathlib import Path

from src.kaggle_trace_export import export_qualitative_traces

_out = Path("/kaggle/working/qualitative_traces_export.csv")
if not _out.parent.is_dir():
    _out = Path("qualitative_traces_export.csv")

_qual = export_qualitative_traces(
    EVAL_LLMS[0],
    [("reading_the_air", task_df)],
    model_name=getattr(EVAL_LLMS[0], "name", "unknown"),
    output_path=str(_out),
)
print(f"Wrote qualitative traces: {len(_qual)} rows -> {_out}")
_qual.head()
"""
    if not any("kaggle_trace_export" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            6,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    if not any("load_gemma_judge_llm" in "".join(c.get("source", [])) for c in nb["cells"]):
        nb["cells"].insert(
            7,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(JUDGE_CELL),
            },
        )


def main() -> None:
    for name, fn in [
        ("task_false_belief_transfer.ipynb", patch_false_belief),
        ("task_hybrid_social_arc.ipynb", patch_hybrid),
        ("task_metacognitive_social.ipynb", patch_meta),
        ("task_reading_the_air_transfer.ipynb", patch_reading_air),
    ]:
        path = KG / name
        nb = json.loads(path.read_text(encoding="utf-8"))
        fn(nb)
        path.write_text(json.dumps(nb, indent=1), encoding="utf-8")
        print("Patched", path)


if __name__ == "__main__":
    main()
