"""SFT fine-tuning with QLoRA (mirrors Project 19)."""
import threading
from app.core.config import settings

_job = {"stage": "idle", "progress": 0.0, "loss": None, "error": None}


def get_status() -> dict:
    return dict(_job)


def _run_sft():
    global _job
    _job = {"stage": "sft", "progress": 0.0, "loss": None, "error": None}
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments
        from peft import LoraConfig, get_peft_model
        from trl import SFTTrainer
        from app.core.dataset import load_sft_dataset

        _job["progress"] = 0.1
        tokenizer = AutoTokenizer.from_pretrained(settings.BASE_MODEL)
        tokenizer.pad_token = tokenizer.eos_token
        model = AutoModelForCausalLM.from_pretrained(settings.BASE_MODEL)
        lora_cfg = LoraConfig(r=settings.LORA_RANK, lora_alpha=settings.LORA_ALPHA,
                              target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM")
        model = get_peft_model(model, lora_cfg)
        _job["progress"] = 0.3
        ds = load_sft_dataset()
        args = TrainingArguments(output_dir=settings.SFT_ADAPTER_PATH,
                                 num_train_epochs=settings.NUM_EPOCHS,
                                 per_device_train_batch_size=4,
                                 learning_rate=settings.LEARNING_RATE,
                                 logging_steps=10, save_strategy="epoch")
        trainer = SFTTrainer(model=model, tokenizer=tokenizer, train_dataset=ds,
                             dataset_text_field="text", args=args)
        trainer.train()
        _job["progress"] = 1.0
        _job["stage"] = "sft_done"
        _job["loss"] = trainer.state.log_history[-1].get("loss")
    except Exception as e:
        _job["stage"] = "error"
        _job["error"] = str(e)


def start_sft():
    if _job["stage"] in ("sft", "dpo"):
        return {"message": "Training already running"}
    threading.Thread(target=_run_sft, daemon=True).start()
    return {"message": "SFT training started"}
