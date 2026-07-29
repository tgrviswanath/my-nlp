"""
Approximate token cost tracking.
Prices per 1M tokens (update as needed).
"""
COST_PER_1M = {
    "llama3.2": {"input": 0.0, "output": 0.0},   # self-hosted
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 5.0, "output": 15.0},
    "claude-3-haiku": {"input": 0.25, "output": 1.25},
}

_cost_log: list[dict] = []


def record(model: str, input_tokens: int, output_tokens: int, trace_id: str = ""):
    rates = COST_PER_1M.get(model, {"input": 0.0, "output": 0.0})
    cost = (input_tokens * rates["input"] + output_tokens * rates["output"]) / 1_000_000
    entry = {
        "model": model, "input_tokens": input_tokens,
        "output_tokens": output_tokens, "cost_usd": round(cost, 6),
        "trace_id": trace_id,
    }
    _cost_log.append(entry)
    return entry


def get_report() -> dict:
    total = sum(e["cost_usd"] for e in _cost_log)
    return {"total_cost_usd": round(total, 6),
            "total_calls": len(_cost_log), "log": _cost_log[-50:]}
