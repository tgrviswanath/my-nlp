"""Use LLaVA to describe image content."""
import base64
import ollama
from app.core.config import settings


def describe_image(image_bytes: bytes) -> str:
    """Send image bytes to LLaVA and return description."""
    b64 = base64.b64encode(image_bytes).decode()
    try:
        resp = ollama.chat(
            model=settings.VISION_MODEL,
            messages=[{
                "role": "user",
                "content": "Describe this image in detail. If it contains a table or chart, extract the data.",
                "images": [b64],
            }],
        )
        return resp["message"]["content"].strip()
    except Exception as e:
        return f"[Vision unavailable: {e}]"
