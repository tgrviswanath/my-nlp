"""Unit tests for prompt–eval loop helpers (no Ollama required for store/compare)."""
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "eval-service"))

from app.core import prompt_loop as pl


def test_default_samples_seeded(tmp_path, monkeypatch):
    monkeypatch.setattr(pl, "_DATA_DIR", tmp_path)
    monkeypatch.setattr(pl, "_SAMPLES_PATH", tmp_path / "eval_samples.json")
    monkeypatch.setattr(pl, "_EXPERIMENTS_PATH", tmp_path / "prompt_experiments.json")
    samples = pl.get_samples()
    assert len(samples) >= 3
    assert samples[0]["question"]


def test_compare_experiments_recommends_winner(tmp_path, monkeypatch):
    monkeypatch.setattr(pl, "_DATA_DIR", tmp_path)
    monkeypatch.setattr(pl, "_SAMPLES_PATH", tmp_path / "eval_samples.json")
    monkeypatch.setattr(pl, "_EXPERIMENTS_PATH", tmp_path / "prompt_experiments.json")

    experiments = {
        "experiments": [
            {
                "experiment_id": "aaa11111",
                "label": "loose",
                "prompt_template": "Answer: {question}",
                "aggregate_scores": {"ragas_overall": 0.5, "judge_overall": 3.0},
            },
            {
                "experiment_id": "bbb22222",
                "label": "strict",
                "prompt_template": "Only use context. {question}",
                "aggregate_scores": {"ragas_overall": 0.85, "judge_overall": 4.2},
            },
        ]
    }
    pl._save_json(pl._EXPERIMENTS_PATH, experiments)
    result = pl.compare_experiments("aaa11111", "bbb22222")
    assert "deltas" in result
    assert result["deltas"]["ragas_overall"]["direction"] == "improved"
    assert "Prefer experiment B" in result["recommendation"]


def test_run_prompt_loop_mocked(tmp_path, monkeypatch):
    monkeypatch.setattr(pl, "_DATA_DIR", tmp_path)
    monkeypatch.setattr(pl, "_SAMPLES_PATH", tmp_path / "eval_samples.json")
    monkeypatch.setattr(pl, "_EXPERIMENTS_PATH", tmp_path / "prompt_experiments.json")
    pl.set_samples(
        [
            {
                "id": "t1",
                "question": "Capital of France?",
                "context": ["Paris is the capital."],
                "ground_truth": "Paris",
            }
        ]
    )

    monkeypatch.setattr(pl, "_generate", lambda *a, **k: "Paris")
    monkeypatch.setattr(
        pl,
        "_score_sample",
        lambda *a, **k: {"ragas_overall": 0.9, "judge_overall": 4.5},
    )

    result = pl.run_prompt_loop("Q: {question}\nC: {context}\nA:", label="unit")
    assert result["experiment_id"]
    assert result["aggregate_scores"]["ragas_overall"] == 0.9
    assert result["samples"][0]["answer"] == "Paris"
    assert len(pl.list_experiments()) == 1
