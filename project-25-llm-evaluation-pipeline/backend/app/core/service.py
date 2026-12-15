import httpx
from app.core.config import settings

NLP_URL = settings.NLP_SERVICE_URL


async def _post(path: str, payload: dict, timeout: float = 180.0) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{NLP_URL}{path}", json=payload, timeout=timeout)
        r.raise_for_status()
        return r.json()


async def _get(path: str, timeout: float = 30.0) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{NLP_URL}{path}", timeout=timeout)
        r.raise_for_status()
        return r.json()


async def _put(path: str, payload: dict, timeout: float = 30.0) -> dict:
    async with httpx.AsyncClient() as client:
        r = await client.put(f"{NLP_URL}{path}", json=payload, timeout=timeout)
        r.raise_for_status()
        return r.json()


async def run_evaluation(payload: dict) -> dict:
    return await _post("/api/v1/eval/run", payload, timeout=180.0)


async def list_runs() -> dict:
    return await _get("/api/v1/eval/runs")


async def compare_runs(run_id_a: str, run_id_b: str) -> dict:
    return await _post(
        "/api/v1/eval/compare",
        {"run_id_a": run_id_a, "run_id_b": run_id_b},
    )


async def get_samples() -> dict:
    return await _get("/api/v1/eval/prompt-loop/samples")


async def get_default_prompt() -> dict:
    return await _get("/api/v1/eval/prompt-loop/default-prompt")


async def run_prompt_loop(payload: dict) -> dict:
    # Full loop can take several minutes (generate + eval per sample)
    return await _post("/api/v1/eval/prompt-loop/run", payload, timeout=600.0)


async def list_experiments() -> dict:
    return await _get("/api/v1/eval/prompt-loop/experiments")


async def compare_experiments(experiment_id_a: str, experiment_id_b: str) -> dict:
    return await _post(
        "/api/v1/eval/prompt-loop/compare",
        {"experiment_id_a": experiment_id_a, "experiment_id_b": experiment_id_b},
    )
