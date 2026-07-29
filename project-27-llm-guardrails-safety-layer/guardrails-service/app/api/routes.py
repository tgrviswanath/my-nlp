import ollama
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.prompt_injection import detect_injection
from app.core.pii_detector import detect_and_redact
from app.core.toxicity import check_toxicity
from app.core.topic_guard import check_topic, set_allowed_topics, get_allowed_topics
from app.core.output_validator import validate_output
from app.core.config import settings

router = APIRouter(prefix="/api/v1", tags=["guard"])

# In-memory violation log
_violations: list[dict] = []


class CheckInput(BaseModel):
    text: str
    direction: str = "input"           # input | output
    check_topic_guard: bool = True
    allowed_topics: list[str] = []


class ChatInput(BaseModel):
    message: str
    check_topic_guard: bool = True


class TopicConfig(BaseModel):
    topics: list[str]


def _run_input_checks(text: str, check_topic: bool, allowed_topics: list[str]) -> dict:
    """Run all input-side guardrail checks."""
    injection = detect_injection(text)
    pii = detect_and_redact(text)
    toxic = check_toxicity(text)
    topic = check_topic(pii["redacted_text"], allowed_topics or None) if check_topic else {"on_topic": True}

    safe = (
        injection["safe"]
        and not toxic["toxic"]
        and topic.get("on_topic", True)
    )
    violations = []
    if not injection["safe"]:
        violations.append({"layer": "prompt_injection", "severity": "high",
                           "detail": f"Risk score: {injection['risk_score']}"})
    if toxic["toxic"]:
        violations.append({"layer": "toxicity", "severity": "medium",
                           "detail": f"Score: {toxic['score']}"})
    if not topic.get("on_topic", True):
        violations.append({"layer": "topic_guard", "severity": "low",
                           "detail": f"Detected: {topic.get('detected_topic', 'unknown')}"})

    return {
        "safe": safe,
        "redacted_text": pii["redacted_text"],
        "violations": violations,
        "checks": {
            "prompt_injection": injection,
            "pii": pii,
            "toxicity": toxic,
            "topic": topic,
        },
    }


@router.post("/guard/check")
def guard_check(body: CheckInput):
    """Run guardrail checks on input or output text."""
    if body.direction == "output":
        validation = validate_output(body.text)
        result = {
            "text": body.text,
            "direction": "output",
            "safe": validation["valid"],
            "checks": {"output_validation": validation},
            "violations": [{"layer": "output_validator", "severity": "medium", "detail": i["detail"]}
                           for i in validation["issues"]],
        }
    else:
        result = _run_input_checks(body.text, body.check_topic_guard, body.allowed_topics)
        result["direction"] = "input"

    # Log violations
    if result.get("violations"):
        _violations.extend(result["violations"])

    return result


@router.post("/guard/chat")
def guarded_chat(body: ChatInput):
    """Guarded LLM chat: check input -> call LLM -> check output."""
    # Step 1: check input
    input_check = _run_input_checks(body.message, body.check_topic_guard, [])
    if not input_check["safe"]:
        return {
            "blocked": True,
            "stage": "input",
            "violations": input_check["violations"],
            "response": None,
        }

    # Step 2: call LLM with redacted text
    safe_input = input_check["redacted_text"]
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": safe_input}],
        )
        raw_output = resp["message"]["content"].strip()
    except Exception as e:
        return {"blocked": True, "stage": "llm", "violations": [],
                "response": None, "error": str(e)}

    # Step 3: check output
    output_check = validate_output(raw_output)
    if not output_check["valid"]:
        _violations.extend([{"layer": "output_validator", "severity": "medium", "detail": i["detail"]}
                             for i in output_check["issues"]])

    return {
        "blocked": False,
        "stage": "complete",
        "violations": [],
        "response": output_check["sanitized_text"],
        "input_checks": input_check["checks"],
        "output_checks": output_check,
    }


@router.get("/guard/violations")
def get_violations():
    """Return the violation log."""
    return {"violations": _violations[-50:], "total": len(_violations)}


@router.post("/guard/topics")
def update_topics(body: TopicConfig):
    """Update the allowed topic list."""
    set_allowed_topics(body.topics)
    return {"allowed_topics": get_allowed_topics()}


@router.get("/guard/topics")
def list_topics():
    return {"allowed_topics": get_allowed_topics()}
