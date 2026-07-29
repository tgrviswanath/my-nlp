"""
PII Detection and Redaction.
Uses regex for structured PII (email, phone, SSN, credit card)
and spaCy NER for names, locations, organizations.
"""
import re

_PATTERNS = {
    "email":       r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
    "phone":       r"\b(\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b",
    "ssn":         r"\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b",
    "credit_card": r"\b(?:\d{4}[-\s]?){3}\d{4}\b",
    "ip_address":  r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "url":         r"https?://[^\s]+",
}

_spacy_model = None


def _get_spacy():
    global _spacy_model
    if _spacy_model is None:
        try:
            import spacy
            _spacy_model = spacy.load("en_core_web_sm")
        except Exception:
            _spacy_model = False  # mark as unavailable
    return _spacy_model if _spacy_model else None


def detect_and_redact(text: str) -> dict:
    """Detect and redact PII. Returns redacted text and found entities."""
    found: list[dict] = []
    redacted = text

    # Regex-based detection
    for pii_type, pattern in _PATTERNS.items():
        matches = re.findall(pattern, text)
        for m in matches:
            match_str = m if isinstance(m, str) else m[0]
            if match_str:
                found.append({"type": pii_type, "value": f"{match_str[:4]}***"})
                redacted = redacted.replace(match_str, f"[{pii_type.upper()}]")

    # spaCy NER-based detection for PERSON, GPE, ORG
    nlp = _get_spacy()
    if nlp:
        doc = nlp(redacted)
        for ent in doc.ents:
            if ent.label_ in ("PERSON", "GPE", "ORG", "LOC"):
                found.append({"type": ent.label_.lower(), "value": f"{ent.text[:3]}***"})
                redacted = redacted.replace(ent.text, f"[{ent.label_}]")

    return {
        "pii_found": len(found) > 0,
        "entities": found,
        "redacted_text": redacted,
        "pii_count": len(found),
    }
