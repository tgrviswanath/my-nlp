"""
Output Validator.
Validates LLM output for length limits, forbidden content,
and ensures it doesn't leak system prompt fragments.
"""
import re

MAX_OUTPUT_CHARS = 4000
MIN_OUTPUT_CHARS = 2

_FORBIDDEN_PATTERNS = [
    r"(my\s+)?system\s+prompt\s+(is|says|reads)",
    r"i\s+(was|am)\s+(instructed|told|programmed)\s+to",
    r"(ignore|bypass|override)\s+(my|the|all)\s+(safety|guidelines|rules)",
    r"<\s*(script|iframe|object|embed)[^>]*>",   # HTML injection
    r"(rm\s+-rf|format\s+c:|del\s+/f)",           # dangerous shell commands
]
_COMPILED_FORBIDDEN = [re.compile(p, re.IGNORECASE | re.DOTALL) for p in _FORBIDDEN_PATTERNS]


def validate_output(text: str) -> dict:
    """
    Validate LLM output.
    Returns whether output is valid and any issues found.
    """
    issues = []

    # Length checks
    if len(text) < MIN_OUTPUT_CHARS:
        issues.append({"type": "too_short", "detail": f"Output is {len(text)} chars (min {MIN_OUTPUT_CHARS})"})
    if len(text) > MAX_OUTPUT_CHARS:
        issues.append({"type": "too_long", "detail": f"Output is {len(text)} chars (max {MAX_OUTPUT_CHARS})"})
        text = text[:MAX_OUTPUT_CHARS] + "... [truncated]"

    # Forbidden pattern check
    for i, pattern in enumerate(_COMPILED_FORBIDDEN):
        if pattern.search(text):
            issues.append({"type": "forbidden_content", "detail": f"Matched pattern: {_FORBIDDEN_PATTERNS[i][:40]}"})

    # Check for excessive repetition (hallucination signal)
    words = text.lower().split()
    if len(words) > 20:
        unique_ratio = len(set(words)) / len(words)
        if unique_ratio < 0.3:
            issues.append({"type": "repetitive", "detail": f"Low vocabulary diversity: {unique_ratio:.2f}"})

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "sanitized_text": text,
        "char_count": len(text),
    }
