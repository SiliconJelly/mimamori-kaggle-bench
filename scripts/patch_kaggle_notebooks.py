#!/usr/bin/env python3
"""Patch ``datasets/notebooks/*.ipynb``: import tasks from src, edge model matrix, trace export."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KG = ROOT / "datasets" / "notebooks"


def _src_lines(s: str) -> list[str]:
    lines = [ln + "\n" for ln in s.splitlines()]
    if lines and lines[-1] == "\n":
        lines[-1] = ""
    return lines


RESOLVE_SRC_ROOT = """def _resolve_src_root():
    \"\"\"Find Mimamori runtime and make ``src.*`` imports work.

    Normal layout: ``<root>/src/tasks/hybrid_social_arc.py``.

    Kaggle dataset zips often add an extra directory level, e.g.
    ``/kaggle/input/mimamori-bench-runtime/<repo>/src/tasks/hybrid_social_arc.py``.

    Hub-style mounts (Add Data from your profile) appear as
    ``/kaggle/input/datasets/<owner>/mimamori-bench-runtime/`` with code under
    ``.kaggle_upload/runtime/src/...``; those roots are discovered without scanning
    unrelated competition trees.

    Kaggle may also hoist ``tasks/*`` to the dataset root (no ``src/``). Those
    trees are mirrored under ``/kaggle/working`` so ``from src.tasks...`` works.
    Partial trees (``tasks`` only, or ``src/tasks`` without ``src/schemas``) are
    skipped so ``MIMAMORI_RUNTIME_ROOT`` or an early ``/kaggle/input`` mount cannot
    shadow the full ``mimamori-bench-runtime`` dataset.

    Set ``MIMAMORI_DEBUG_INPUT=1`` to print candidate paths discovered under
    ``/kaggle/input/mimamori-bench-runtime`` (for one-off layout debugging).

    Set ``MIMAMORI_ALLOW_PARENT_PATH=1`` to also search ``..`` (local notebooks only;
    disabled by default so competition bundles cannot shadow the runtime dataset).
    \"\"\"
    import os
    import shutil
    import sys
    from pathlib import Path

    def _debug_input_tree() -> None:
        if os.environ.get("MIMAMORI_DEBUG_INPUT", "").strip() not in ("1", "true", "yes"):
            return
        bases = [
            Path("/kaggle/input/mimamori-bench-runtime"),
            Path("/kaggle/input/datasets"),
        ]
        for base in bases:
            print("[mimamori] MIMAMORI_DEBUG_INPUT: scanning for src/tasks/hybrid_social_arc.py under", base)
            if not base.is_dir():
                print("  (missing)")
                continue
            n = 0
            try:
                for hit in sorted(base.rglob("hybrid_social_arc.py")):
                    if hit.parent.name != "tasks" or hit.parent.parent.name != "src":
                        continue
                    print(" ", hit)
                    n += 1
                    if n >= 20:
                        print("  ... (truncated after 20 hits)")
                        break
            except OSError as e:
                print("  scan failed:", e)
            if n == 0:
                print("  (no matching hybrid_social_arc.py under this base)")

    def _nested_repo_roots_under(mount: Path) -> list[Path]:
        \"\"\"Return inner repo roots ``<r>/src/tasks/hybrid_social_arc.py`` when ``mount`` is only a dataset wrapper.\"\"\"
        if not mount.is_dir():
            return []
        if (mount / "src" / "tasks" / "hybrid_social_arc.py").is_file():
            return []
        found: list[Path] = []
        try:
            for hit in sorted(mount.rglob("hybrid_social_arc.py")):
                if hit.name != "hybrid_social_arc.py":
                    continue
                if hit.parent.name != "tasks":
                    continue
                inner = hit.parent.parent
                if inner.name != "src":
                    continue
                rt = inner.parent
                marker = rt / "src" / "tasks" / "hybrid_social_arc.py"
                if marker.is_file():
                    found.append(rt.resolve())
        except OSError:
            return found
        return found

    def _datasets_hub_runtime_mounts() -> list[Path]:
        \"\"\"``/kaggle/input/datasets/<owner>/<dataset>/`` when dataset is the runtime bundle.\"\"\"
        hub = Path("/kaggle/input") / "datasets"
        if not hub.is_dir():
            return []
        out: list[Path] = []
        try:
            for owner in sorted(hub.iterdir()):
                if not owner.is_dir():
                    continue
                for ds in sorted(owner.iterdir()):
                    if not ds.is_dir():
                        continue
                    low = ds.name.lower()
                    if low == "mimamori-bench-runtime" or (
                        "mimamori" in low and "bench" in low and "runtime" in low
                    ):
                        out.append(ds)
        except OSError:
            return []
        return out

    def _prune_sys_path_for_src_import() -> None:
        \"\"\"Remove ``sys.path`` entries that *are* the ``src`` package dir.

        ``from src.tasks...`` requires the **repository root** (parent of ``src``) on
        ``sys.path``. Accidentally inserting ``.../some-mount/src`` makes Python
        look for ``.../src/src/...`` and collides with unrelated ``src`` trees from
        other Kaggle inputs or the competition bundle.
        \"\"\"
        fixed: list[str] = []
        for entry in list(sys.path):
            if not entry:
                fixed.append(entry)
                continue
            try:
                p = Path(entry).resolve()
            except OSError:
                fixed.append(entry)
                continue
            if p.name == "src" and (p / "tasks" / "hybrid_social_arc.py").is_file():
                continue
            fixed.append(entry)
        sys.path[:] = fixed

    def _runtime_candidates():
        # Kaggle layout: ``/kaggle/input/<dataset-slug>/`` only. Never walk unrelated
        # competition mounts — they often contain partial ``src/`` trees that break
        # ``import src`` or shadow the real runtime.
        out: list[Path] = []
        kaggle_input = Path("/kaggle/input")
        if kaggle_input.is_dir():
            preferred = kaggle_input / "mimamori-bench-runtime"
            if preferred.is_dir():
                out.append(preferred)
                out.extend(_nested_repo_roots_under(preferred))
            for hub_mount in _datasets_hub_runtime_mounts():
                out.append(hub_mount)
                out.extend(_nested_repo_roots_under(hub_mount))
            env_rt = os.environ.get("MIMAMORI_RUNTIME_ROOT", "").strip()
            if env_rt:
                er = Path(env_rt)
                if er.is_dir():
                    out.append(er)
                    out.extend(_nested_repo_roots_under(er))
        if os.environ.get("MIMAMORI_ALLOW_PARENT_PATH", "").strip() in ("1", "true", "yes"):
            parent = Path("..").resolve()
            if parent.is_dir():
                out.append(parent)
                out.extend(_nested_repo_roots_under(parent))
        seen: set[str] = set()
        uniq: list[Path] = []
        for p in out:
            key = str(p.resolve())
            if key not in seen:
                seen.add(key)
                uniq.append(p)
        return uniq

    _prune_sys_path_for_src_import()
    _debug_input_tree()

    def _nested_src_root_ok(rt: Path) -> bool:
        \"\"\"Repo root with ``src/tasks`` and ``src/schemas`` (tasks import sibling packages).\"\"\"
        return (
            (rt / "src" / "tasks" / "hybrid_social_arc.py").is_file()
            and (rt / "src" / "schemas" / "task_outputs.py").is_file()
        )

    def _flat_runtime_root_ok(rt: Path) -> bool:
        \"\"\"Hoisted runtime: ``tasks`` and ``schemas`` as siblings at ``rt`` root.\"\"\"
        return (
            (rt / "tasks" / "hybrid_social_arc.py").is_file()
            and (rt / "schemas" / "task_outputs.py").is_file()
        )

    def _flat_runtime_mirror(runtime_root: Path) -> Path:
        mirror_base = Path("/kaggle/working/_mimamori_runtime_mirror_v6")
        stamp = mirror_base / ".stamp"
        target = str(runtime_root.resolve())
        if stamp.is_file() and stamp.read_text().strip() == target:
            mb = str(mirror_base.resolve())
            if mb not in sys.path:
                sys.path.insert(0, mb)
            return mirror_base
        if mirror_base.exists():
            shutil.rmtree(mirror_base, ignore_errors=True)
        mirror_src = mirror_base / "src"
        mirror_src.mkdir(parents=True)
        skip = {"dataset-metadata.json", "kernel-metadata.json"}
        for entry in sorted(runtime_root.iterdir()):
            if entry.name.startswith(".") or entry.name in skip:
                continue
            dest = mirror_src / entry.name
            try:
                os.symlink(entry.resolve(), dest, target_is_directory=entry.is_dir())
            except OSError:
                if entry.is_dir():
                    shutil.copytree(entry, dest)
                else:
                    shutil.copy2(entry, dest)
        stamp.write_text(target)
        mb = str(mirror_base.resolve())
        if mb not in sys.path:
            sys.path.insert(0, mb)
        return mirror_base

    for root in _runtime_candidates():
        if _nested_src_root_ok(root):
            r = str(root.resolve())
            if r not in sys.path:
                sys.path.insert(0, r)
            if Path("/kaggle/input").is_dir():
                print(f"[mimamori] Added runtime to sys.path: {r}")
            return root
        if _flat_runtime_root_ok(root):
            return _flat_runtime_mirror(root)
    return None
"""

# After ``_resolve_src_root()`` is defined, call once and fail clearly on Kaggle when
# the runtime dataset is missing or renamed.
RUNTIME_ROOT_GUARD = """_mimamori_root = _resolve_src_root()
if _mimamori_root is None:
    _msg = (
        "Could not locate a complete Mimamori runtime (need src/tasks/hybrid_social_arc.py "
        "and src/schemas/task_outputs.py, or hoisted tasks/ + schemas/). "
        "On Kaggle: attach the full mimamori-bench-runtime dataset. If your zip nests folders "
        "(e.g. .../repo-main/src/tasks/...), set MIMAMORI_RUNTIME_ROOT to the repo root that "
        "contains both ``src/tasks`` and ``src/schemas``. MIMAMORI_DEBUG_INPUT=1 lists "
        "hits under /kaggle/input/mimamori-bench-runtime and /kaggle/input/datasets. "
        "If the dataset only appears under ``.../datasets/<you>/mimamori-bench-runtime/``, "
        "attach it from the Datasets tab or set MIMAMORI_RUNTIME_ROOT to the folder that "
        "contains ``src/tasks`` (often ``.../.kaggle_upload/runtime``). "
        "For a local git checkout outside /kaggle/input, set MIMAMORI_ALLOW_PARENT_PATH=1."
    )
    _kin = Path("/kaggle/input")
    if _kin.is_dir():
        _names = sorted(p.name for p in _kin.iterdir() if p.is_dir())
        _msg += f"  Folders under /kaggle/input: {_names}"
    raise FileNotFoundError(_msg)
"""

EDGE_REGISTRY_CELL = """from src.tasks.hybrid_social_arc import TASK_SYMBOL

assert callable(TASK_SYMBOL), (
    "Run the runtime + data cells above first (``src`` on path and ``task_df`` loaded), or Run All."
)

MODEL_MODE = "edge_matrix"  # single key, "both", or "edge_matrix"
MODEL_PATHS = {
    "medgemma_4b_it": None,
    "bonsai_8b": None,
    "shisa": None,
    "rakuten_8x7b": None,
}

if MODEL_MODE in {
    "medgemma_4b_it",
    "bonsai_8b",
    "shisa",
    "rakuten_8x7b",
    "both",
    "edge_matrix",
}:
    try:
        import llama_cpp  # noqa: F401
    except Exception:
        import subprocess, sys
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "llama-cpp-python"]
        )

from src.model_registry import benchmark_scoreboard, resolve_model_selection

print("Available benchmark registry entries (ascending parameter size):")
for _spec in benchmark_scoreboard():
    print(
        f"- {_spec['label']} [{_spec['key']}] | "
        f"{_spec['architecture']} | {_spec['edge_profile']}"
    )
print(
    "Attach four GGUF Kaggle Models (Add data → Models), V1 profile weights, e.g. "
    "medgemma-4b-it-gguf, bonsai-8b-gguf, shisa-v2-1-8b-gguf, rakuten-ai-2-0-8x7b-gguf. "
    "Optional: set MODEL_PATHS entries to explicit .gguf paths. Hub fallback filenames are "
    "pinned in src/model_registry.py (HF_TOKEN / HUGGING_FACE_HUB_TOKEN User Secret helps "
    "if a mirror repo is gated)."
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


JUDGE_CELL = """import sys
from pathlib import Path


def _ensure_src_path_for_judge() -> None:
    \"\"\"Ensure ``from src.judge_evaluator`` works when this cell runs alone.\"\"\"
    try:
        import src.judge_evaluator  # noqa: F401

        return
    except ImportError:
        pass
    _fn = globals().get("_resolve_src_root")
    if callable(_fn):
        _fn()
        try:
            import src.judge_evaluator  # noqa: F401

            return
        except ImportError:
            pass

    def _try_root(root: Path) -> bool:
        if not (root / "src" / "judge_evaluator.py").is_file():
            return False
        s = str(root.resolve())
        if s not in sys.path:
            sys.path.insert(0, s)
        try:
            import src.judge_evaluator  # noqa: F401

            return True
        except ImportError:
            if sys.path and sys.path[0] == s:
                sys.path.pop(0)
            return False

    kaggle_input = Path("/kaggle/input")
    if kaggle_input.is_dir():
        for js in sorted(kaggle_input.rglob("judge_evaluator.py")):
            if js.parent.name == "src" and _try_root(js.parent.parent):
                return
    for mirror in (
        Path("/kaggle/working/_mimamori_runtime_mirror_v6"),
        Path("/kaggle/working/_mimamori_runtime_mirror_v5"),
        Path("/kaggle/working/_mimamori_runtime_mirror_v4"),
    ):
        if _try_root(mirror):
            return
    _try_root(Path("..").resolve())


_ensure_src_path_for_judge()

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


def _upsert_judge_cell(nb: dict) -> None:
    """Replace an existing judge cell or insert ``JUDGE_CELL`` after the trace-export cell."""
    for cell in nb["cells"]:
        if cell.get("cell_type") != "code":
            continue
        if "load_gemma_judge_llm" in "".join(cell.get("source", [])):
            cell["source"] = _src_lines(JUDGE_CELL)
            return
    insert_at = len(nb["cells"])
    for i, cell in enumerate(nb["cells"]):
        if cell.get("cell_type") != "code":
            continue
        if "kaggle_trace_export" in "".join(cell.get("source", [])):
            insert_at = i + 1
            break
    nb["cells"].insert(
        insert_at,
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": _src_lines(JUDGE_CELL),
        },
    )


def _make_import_cell(task_symbol: str) -> str:
    return f"""import os
import sys
from pathlib import Path

try:
    from kaggle_secrets import UserSecretsClient

    _sec = UserSecretsClient()
    _hf_tok = None
    for _sn in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"):
        try:
            _hf_tok = _sec.get_secret(_sn)
        except Exception:
            _hf_tok = None
        if _hf_tok:
            break
    if _hf_tok:
        _t = str(_hf_tok).strip()
        os.environ["HF_TOKEN"] = _t
        os.environ["HUGGING_FACE_HUB_TOKEN"] = _t
        try:
            from huggingface_hub import login

            login(token=_t, add_to_git_credential=False)
        except Exception:
            pass
except Exception:
    pass

try:
    import kaggle_benchmarks as kbench
except Exception:
    import subprocess
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "-q",
         "protobuf==5.29.6", "kaggle-benchmarks"]
    )
    import kaggle_benchmarks as kbench

import pandas as pd

{RESOLVE_SRC_ROOT.strip()}

{RUNTIME_ROOT_GUARD.strip()}

from src.tasks.hybrid_social_arc import {task_symbol}
"""


def _eval_cell_index(nb: dict, task_symbol: str) -> int:
    needle = f"assert callable({task_symbol})"
    for i, cell in enumerate(nb["cells"]):
        if cell.get("cell_type") != "code":
            continue
        if needle in "".join(cell.get("source", [])):
            return i
    raise RuntimeError(f"notebook: missing evaluation cell ({needle})")


GGUF_PATHS_CELL = """# Resolved .gguf paths under /kaggle/input (kernel ``model_sources`` profile).
# Run after the runtime import cell; keys align with ``MODEL_PATHS`` in the evaluation cell.
from src.model_registry import print_resolved_gguf_paths

_print_paths = {
    "medgemma_4b_it": None,
    "bonsai_8b": None,
    "shisa": None,
    "rakuten_8x7b": None,
}
print_resolved_gguf_paths(_print_paths)
"""


def _ensure_gguf_paths_cell(nb: dict) -> None:
    if any("print_resolved_gguf_paths" in "".join(c.get("source", [])) for c in nb["cells"]):
        return
    insert_at = 4  # after markdown(0), import(1), stub(2), data(3)
    nb["cells"].insert(
        insert_at,
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": _src_lines(GGUF_PATHS_CELL),
        },
    )


def _patch_eval_csv_cell(nb: dict) -> None:
    """Prefer ``mimamori-bench-data`` and ``/kaggle/input/datasets``; never rglob all mounts."""
    needle = 'matches = sorted(root.rglob("hybrid_social_arc_eval.csv"))'
    repl = """matches: list[Path] = []
    _mdb = root / "mimamori-bench-data"
    if _mdb.is_dir():
        _hit = _mdb / "hybrid_social_arc_eval.csv"
        if _hit.is_file():
            return str(_hit)
        try:
            matches.extend(sorted(_mdb.rglob("hybrid_social_arc_eval.csv")))
        except OSError:
            pass
    _hub = root / "datasets"
    if _hub.is_dir():
        try:
            for _cand in sorted(_hub.rglob("hybrid_social_arc_eval.csv")):
                if any("mimamori" in part.lower() for part in _cand.parts):
                    matches.append(_cand)
        except OSError:
            pass
    matches = sorted({str(p): p for p in matches}.values())"""
    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        if needle not in src or "def resolve_eval_csv" not in src:
            continue
        cell["source"] = _src_lines(src.replace(needle, repl, 1))
        return


def patch_false_belief(nb: dict) -> None:
    nb["cells"][1]["source"] = _src_lines(_make_import_cell("false_belief_transfer"))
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
    _ensure_gguf_paths_cell(nb)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "false_belief_transfer")
    eval_idx = _eval_cell_index(nb, "false_belief_transfer")
    nb["cells"][eval_idx]["source"] = _src_lines(edge)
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
            eval_idx + 1,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    _patch_eval_csv_cell(nb)
    _upsert_judge_cell(nb)


def patch_hybrid(nb: dict) -> None:
    intro = nb["cells"][0].get("source", [])
    if isinstance(intro, list):
        blob = "".join(intro)
        marker = "**Kaggle runtime and models.**"
        if marker not in blob:
            nb["cells"][0]["source"] = intro + [
                "\n",
                marker
                + " Attach the `mimamori-bench-runtime` and `mimamori-bench-data` datasets, "
                + "then four GGUF Kaggle Models (MedGemma 4B IT, Bonsai 8B, Shisa v2.1 Qwen3 8B, "
                + "Rakuten AI 2.0 8x7B Instruct). "
                + "`MODEL_MODE = \"edge_matrix\"` evaluates all four via `llama-cpp-python`. "
                + "The import cell resolves `src` from `/kaggle/input` before the parent directory, "
                + "so a stale competition-bundled tree cannot override the attached runtime.\n",
            ]
    nb["cells"][1]["source"] = _src_lines(_make_import_cell("hybrid_social_arc"))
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
    _ensure_gguf_paths_cell(nb)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "hybrid_social_arc")
    eval_idx = _eval_cell_index(nb, "hybrid_social_arc")
    nb["cells"][eval_idx]["source"] = _src_lines(edge)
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
            eval_idx + 1,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    _patch_eval_csv_cell(nb)
    _upsert_judge_cell(nb)


def patch_meta(nb: dict) -> None:
    nb["cells"][1]["source"] = _src_lines(_make_import_cell("metacognitive_social"))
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
    _ensure_gguf_paths_cell(nb)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "metacognitive_social")
    eval_idx = _eval_cell_index(nb, "metacognitive_social")
    nb["cells"][eval_idx]["source"] = _src_lines(edge)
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
            eval_idx + 1,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    _patch_eval_csv_cell(nb)
    _upsert_judge_cell(nb)


def patch_reading_air(nb: dict) -> None:
    nb["cells"][1]["source"] = _src_lines(_make_import_cell("reading_the_air_transfer"))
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
    _ensure_gguf_paths_cell(nb)
    edge = EDGE_REGISTRY_CELL.replace("TASK_SYMBOL", "reading_the_air_transfer")
    eval_idx = _eval_cell_index(nb, "reading_the_air_transfer")
    nb["cells"][eval_idx]["source"] = _src_lines(edge)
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
            eval_idx + 1,
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": _src_lines(trace),
            },
        )
    _patch_eval_csv_cell(nb)
    _upsert_judge_cell(nb)


def patch_combined_benchmark_notebook() -> None:
    """Keep ``datasets/notebooks/kaggle_hybrid_agi_benchmark.ipynb`` in sync with ``RESOLVE_SRC_ROOT``."""
    path = ROOT / "datasets" / "notebooks" / "kaggle_hybrid_agi_benchmark.ipynb"
    nb = json.loads(path.read_text(encoding="utf-8"))
    for cell in nb["cells"]:
        if cell.get("cell_type") != "code":
            continue
        full = "".join(cell.get("source", []))
        if "def _resolve_src_root():" not in full:
            continue
        marker = "\n_mimamori_root = _resolve_src_root()\n"
        if marker not in full:
            marker = "\n_resolve_src_root()\n"
            if marker not in full:
                continue
        idx_def = full.index("def _resolve_src_root():")
        idx_call = full.index(marker)
        prefix = full[:idx_def]
        tail = full[idx_call + len(marker) :]
        cell["source"] = _src_lines(
            prefix + RESOLVE_SRC_ROOT.strip() + "\n\n" + RUNTIME_ROOT_GUARD.strip() + "\n" + tail
        )
        break
    _old_csv_scan = (
        "    for candidate in Path(\"/kaggle/input\").rglob(\"hybrid_social_arc_eval.csv\"):\n"
        "        return candidate\n"
    )
    _new_csv_scan = """    root = Path("/kaggle/input")
    if root.is_dir():
        _mdb = root / "mimamori-bench-data"
        if _mdb.is_dir():
            try:
                for _c in sorted(_mdb.rglob("hybrid_social_arc_eval.csv")):
                    return _c
            except OSError:
                pass
        _hub = root / "datasets"
        if _hub.is_dir():
            try:
                for _cand in sorted(_hub.rglob("hybrid_social_arc_eval.csv")):
                    if any("mimamori" in part.lower() for part in _cand.parts):
                        return _cand
            except OSError:
                pass
"""
    for cell in nb["cells"]:
        if cell.get("cell_type") != "code":
            continue
        full = "".join(cell.get("source", []))
        if "def resolve_eval_csv()" not in full or "_hub = root / \"datasets\"" in full:
            continue
        if _old_csv_scan not in full:
            continue
        cell["source"] = _src_lines(full.replace(_old_csv_scan, _new_csv_scan, 1))
        break
    path.write_text(json.dumps(nb, indent=1), encoding="utf-8")
    print("Patched", path)


def main() -> None:
    for name, fn in [
        ("task_false_belief.ipynb", patch_false_belief),
        ("task_hybrid_social_arc.ipynb", patch_hybrid),
        ("task_metacognitive_social.ipynb", patch_meta),
        ("task_reading_the_air.ipynb", patch_reading_air),
    ]:
        path = KG / name
        nb = json.loads(path.read_text(encoding="utf-8"))
        fn(nb)
        path.write_text(json.dumps(nb, indent=1), encoding="utf-8")
        print("Patched", path)
    patch_combined_benchmark_notebook()


if __name__ == "__main__":
    main()
