"""DPO alignment fine-tuning on top of SFT adapter."""
import threading
from pathlib import Path
from app.core.config import settings
from app.core.sft_trainer import _job, get_status


def _run_dpo():
    global _job
    _job = {"stage": "dpo", "progress": 0.0, "loss": None, "error": None}
    try:
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import PeftModel
        from trl import DPOTrainer, DPOConfig
        from app.core.dataset import load_dpo_dataset

        if not Path(settings.SFT_ADAPTER_PATH).exists():
            raise FileNotFoundError("SFT adapter not found. Run SFT training first.")

        _job["progress"] = 0.1
        tokenizer = AutoTokenizer.from_pretrained(settings.BASE_MODEL)
        tokenizer.pad_token = tokenizer.eos_token
        model = AutoModelForCausalLM.from_pretrained(settings.BASE_MODEL)
        model = PeftModel.from_pretrained(model, settings.SFT_ADAPTER_PATH)
        ref_model = AutoModelForCausalLM.from_pretrained(settings.BASE_MODEL)

        _job["progress"] = 0.3
        ds = load_dpo_dataset()
        cfg = DPOConfig(output_dir=settings.DPO_ADAPTER_PATH,
                        num_train_epochs=settings.NUM_EPOCHS,
                        per_device_train_batch_size=2,
                        learning_rate=settings.LEARNING_RATE,
                        beta=0.1, logging_steps=10)
        trainer = DPOTrainer(model=model, ref_model=ref_model,
                             tokenizer=tokenizer, train_dataset=ds, args=cfg)
        trainer.train()
        _job["progress"] = 1.0
        _job["stage"] = "dpo_done"
        _job["loss"] = trainer.state.log_history[-1].get("loss")
    except Exception as e:
        _job["stage"] = "error"
        _job["error"] = str(e)


def start_dpo():
    status = get_status()
    if status["stage"] in ("sft", "dpo"):
        return {"message": "Training already running"}
    threading.Thread(target=_run_dpo, daemon=True).start()
    return {"message": "DPO training started"}
