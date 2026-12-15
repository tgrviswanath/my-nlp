"""
Human preference feedback store for DPO.

Users thumb up/down model answers from the compare UI.
When the same prompt has both a preferred (up) and rejected (down) response,
we export a DPO preference pair:

  { prompt, chosen, rejected }

Pairs are written to data/preference_feedback.jsonl and can be merged into
DPO training via load_dpo_dataset().
"""
from __future__ import annotations

import datetime
import json
import uuid
from pathlib import Path

from app.core.config import settings

_DATA_DIR = Path(settings.FEEDBACK_DIR)
_FEEDBACK_PATH = _DATA_DIR / "preference_feedback.jsonl"
_PAIRS_PATH = _DATA_DIR / "dpo_pairs_from_feedback.jsonl"


def _ensure() -> None:
    _DATA_DIR.mkdir(parents=True, exist_ok=True)


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return rows


def _append_jsonl(path: Path, row: dict) -> None:
    _ensure()
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def add_feedback(
    prompt: str,
    model: str,
    response: str,
    rating: str,
) -> dict:
    """
    rating: 'up' | 'down'
    model: 'base_ollama' | 'sft_model' | 'dpo_model' | custom
    """
    rating = (rating or "").lower().strip()
    if rating not in ("up", "down"):
        return {"error": "rating must be 'up' or 'down'"}
    if not prompt.strip() or not response.strip():
        return {"error": "prompt and response are required"}

    row = {
        "id": str(uuid.uuid4())[:8],
        "timestamp": datetime.datetime.now().isoformat(),
        "prompt": prompt.strip(),
        "model": model.strip() or "unknown",
        "response": response.strip(),
        "rating": rating,
    }
    _append_jsonl(_FEEDBACK_PATH, row)

    pair = _maybe_build_pair(prompt.strip())
    return {"feedback": row, "pair_created": pair}


def _maybe_build_pair(prompt: str) -> dict | None:
    """If this prompt has both up and down ratings, write a DPO pair."""
    rows = [r for r in _read_jsonl(_FEEDBACK_PATH) if r.get("prompt") == prompt]
    ups = [r for r in rows if r.get("rating") == "up"]
    downs = [r for r in rows if r.get("rating") == "down"]
    if not ups or not downs:
        return None

    # Prefer most recent up/down
    chosen = ups[-1]
    rejected = downs[-1]
    if chosen["response"] == rejected["response"]:
        return None

    pair = {
        "id": str(uuid.uuid4())[:8],
        "timestamp": datetime.datetime.now().isoformat(),
        "prompt": prompt,
        "chosen": chosen["response"],
        "rejected": rejected["response"],
        "chosen_model": chosen.get("model"),
        "rejected_model": rejected.get("model"),
        "source": "human_feedback",
    }
    _append_jsonl(_PAIRS_PATH, pair)
    return pair


def list_feedback(limit: int = 100) -> list[dict]:
    rows = _read_jsonl(_FEEDBACK_PATH)
    return list(reversed(rows[-limit:]))


def list_pairs(limit: int = 100) -> list[dict]:
    rows = _read_jsonl(_PAIRS_PATH)
    return list(reversed(rows[-limit:]))


def feedback_stats() -> dict:
    feedback = _read_jsonl(_FEEDBACK_PATH)
    pairs = _read_jsonl(_PAIRS_PATH)
    return {
        "feedback_count": len(feedback),
        "pairs_count": len(pairs),
        "thumbs_up": sum(1 for r in feedback if r.get("rating") == "up"),
        "thumbs_down": sum(1 for r in feedback if r.get("rating") == "down"),
        "feedback_path": str(_FEEDBACK_PATH.resolve()),
        "pairs_path": str(_PAIRS_PATH.resolve()),
    }


def load_feedback_pairs_for_training() -> list[dict]:
    """Return DPO-shaped dicts for merging into the training dataset."""
    return [
        {
            "prompt": r["prompt"],
            "chosen": r["chosen"],
            "rejected": r["rejected"],
        }
        for r in _read_jsonl(_PAIRS_PATH)
        if r.get("prompt") and r.get("chosen") and r.get("rejected")
    ]
