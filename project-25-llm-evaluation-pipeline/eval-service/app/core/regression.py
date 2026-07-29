"""
Eval Regression Tracker.

Stores evaluation run results in memory (JSON-serializable).
In production this would be backed by SQLite/PostgreSQL.

Allows comparing two runs to detect quality regressions,
e.g. after changing a prompt, model, or chunking strategy.
"""
import uuid
import datetime
from typing import Optional

# In-memory store: {run_id: {metadata, scores, samples}}
_runs: dict[str, dict] = {}


def save_run(scores: dict, metadata: dict = None, run_id: str = None) -> str:
    """Persist an evaluation run. Returns the run_id."""
    rid = run_id or str(uuid.uuid4())[:8]
    _runs[rid] = {
        "run_id": rid,
        "timestamp": datetime.datetime.now().isoformat(),
        "metadata": metadata or {},
        "scores": scores,
    }
    return rid


def get_run(run_id: str) -> Optional[dict]:
    return _runs.get(run_id)


def list_runs() -> list[dict]:
    """Return all runs sorted by timestamp descending."""
    return sorted(
        [{"run_id": r["run_id"], "timestamp": r["timestamp"],
          "scores": r["scores"], "metadata": r["metadata"]}
         for r in _runs.values()],
        key=lambda x: x["timestamp"],
        reverse=True,
    )


def compare_runs(run_id_a: str, run_id_b: str) -> dict:
    """Compare scores between two runs. Shows delta per metric."""
    run_a = _runs.get(run_id_a)
    run_b = _runs.get(run_id_b)

    if not run_a:
        return {"error": f"Run '{run_id_a}' not found"}
    if not run_b:
        return {"error": f"Run '{run_id_b}' not found"}

    scores_a = run_a["scores"]
    scores_b = run_b["scores"]

    deltas = {}
    all_keys = set(list(scores_a.keys()) + list(scores_b.keys()))
    for key in all_keys:
        va = scores_a.get(key)
        vb = scores_b.get(key)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            delta = round(vb - va, 4)
            deltas[key] = {
                "run_a": va, "run_b": vb,
                "delta": delta,
                "direction": "improved" if delta > 0.02 else "regressed" if delta < -0.02 else "stable",
            }

    return {
        "run_a": {"id": run_id_a, "timestamp": run_a["timestamp"]},
        "run_b": {"id": run_id_b, "timestamp": run_b["timestamp"]},
        "deltas": deltas,
        "summary": {
            "improved": sum(1 for d in deltas.values() if d["direction"] == "improved"),
            "regressed": sum(1 for d in deltas.values() if d["direction"] == "regressed"),
            "stable": sum(1 for d in deltas.values() if d["direction"] == "stable"),
        },
    }
