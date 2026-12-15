"""Load and format preference datasets for SFT and DPO training."""
from datasets import Dataset, load_dataset

from app.core.config import settings
from app.core.feedback import load_feedback_pairs_for_training


def load_sft_dataset():
    """Load Alpaca for SFT: instruction → response pairs."""
    ds = load_dataset("tatsu-lab/alpaca", split="train")
    ds = ds.select(range(settings.NUM_SAMPLES))

    def format_sft(row):
        prompt = f"### Instruction:\n{row['instruction']}\n"
        if row.get("input"):
            prompt += f"### Input:\n{row['input']}\n"
        prompt += "### Response:\n"
        return {"text": prompt + row["output"]}

    return ds.map(format_sft, remove_columns=ds.column_names)


def load_dpo_dataset():
    """
    Load HH-RLHF for DPO: chosen/rejected preference pairs.
    Optionally prepend human feedback pairs collected from the UI.
    """
    ds = load_dataset(settings.HF_DATASET, split="train")
    ds = ds.select(range(settings.NUM_SAMPLES))

    def format_dpo(row):
        return {
            "prompt": row["chosen"].split("\n\nAssistant:")[0] + "\n\nAssistant:",
            "chosen": row["chosen"].split("\n\nAssistant:")[-1].strip(),
            "rejected": row["rejected"].split("\n\nAssistant:")[-1].strip(),
        }

    formatted = ds.map(format_dpo, remove_columns=ds.column_names)

    if not settings.USE_FEEDBACK_FOR_DPO:
        return formatted

    feedback_pairs = load_feedback_pairs_for_training()
    if not feedback_pairs:
        return formatted

    # Human pairs first so the model sees real preferences early
    human_ds = Dataset.from_list(feedback_pairs)
    return Dataset.from_list(list(human_ds) + list(formatted))
