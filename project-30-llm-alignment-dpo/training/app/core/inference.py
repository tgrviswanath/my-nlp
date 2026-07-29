"""Compare base / SFT / DPO model responses."""
import ollama
from pathlib import Path
from app.core.config import settings


def infer_ollama(prompt: str) -> str:
    try:
        r = ollama.chat(model=settings.OLLAMA_MODEL,
                        messages=[{"role": "user", "content": prompt}])
        return r["message"]["content"].strip()
    except Exception as e:
        return f"[Ollama unavailable: {e}]"


def infer_adapter(prompt: str, adapter_path: str) -> str:
    if not Path(adapter_path).exists():
        return "[Adapter not trained yet]"
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
        from peft import PeftModel
        tokenizer = AutoTokenizer.from_pretrained(settings.BASE_MODEL)
        model = AutoModelForCausalLM.from_pretrained(settings.BASE_MODEL)
        model = PeftModel.from_pretrained(model, adapter_path)
        pipe = pipeline("text-generation", model=model, tokenizer=tokenizer,
                        max_new_tokens=200)
        return pipe(prompt)[0]["generated_text"].replace(prompt, "").strip()
    except Exception as e:
        return f"[Inference error: {e}]"


def compare(prompt: str) -> dict:
    return {
        "prompt": prompt,
        "base_ollama": infer_ollama(prompt),
        "sft_model": infer_adapter(prompt, settings.SFT_ADAPTER_PATH),
        "dpo_model": infer_adapter(prompt, settings.DPO_ADAPTER_PATH),
    }
