"""Human thumbs → DPO preference pair tests."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "training"))

from app.core import feedback as fb


def test_thumbs_create_pair(tmp_path, monkeypatch):
    monkeypatch.setattr(fb, "_DATA_DIR", tmp_path)
    monkeypatch.setattr(fb, "_FEEDBACK_PATH", tmp_path / "preference_feedback.jsonl")
    monkeypatch.setattr(fb, "_PAIRS_PATH", tmp_path / "dpo_pairs_from_feedback.jsonl")

    prompt = "Explain gravity simply."
    up = fb.add_feedback(prompt, "sft_model", "Gravity pulls objects together.", "up")
    assert up["feedback"]["rating"] == "up"
    assert up["pair_created"] is None

    down = fb.add_feedback(prompt, "base_ollama", "Gravity is purple cheese.", "down")
    assert down["pair_created"] is not None
    pair = down["pair_created"]
    assert pair["chosen"] == "Gravity pulls objects together."
    assert pair["rejected"] == "Gravity is purple cheese."
    assert pair["source"] == "human_feedback"

    stats = fb.feedback_stats()
    assert stats["feedback_count"] == 2
    assert stats["pairs_count"] == 1
    assert len(fb.load_feedback_pairs_for_training()) == 1


def test_invalid_rating_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(fb, "_DATA_DIR", tmp_path)
    monkeypatch.setattr(fb, "_FEEDBACK_PATH", tmp_path / "preference_feedback.jsonl")
    monkeypatch.setattr(fb, "_PAIRS_PATH", tmp_path / "dpo_pairs_from_feedback.jsonl")
    result = fb.add_feedback("p", "m", "r", "maybe")
    assert "error" in result
