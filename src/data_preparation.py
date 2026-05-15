"""
src/data_preparation.py
-----------------------
Downloads the SAMSum dataset from Hugging Face Hub and saves
train / validation splits as JSON files under data/.
"""

import os
import json
from datasets import load_dataset


# ── Paths ──────────────────────────────────────────────────────────────────────
# This script lives in  src/  so we go one level up to reach the project root.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR     = os.path.join(PROJECT_ROOT, "data")


def download_and_save():
    # Create data/ folder if it doesn't exist yet
    os.makedirs(DATA_DIR, exist_ok=True)

    print("Downloading SAMSum dataset from Hugging Face Hub...")
    dataset = load_dataset("knkarthick/samsum")

    # ── Train split ────────────────────────────────────────────────────────────
    train_data = [
        {
            "id":       ex["id"],
            "dialogue": ex["dialogue"],
            "summary":  ex["summary"],
        }
        for ex in dataset["train"]
    ]
    train_path = os.path.join(DATA_DIR, "train.json")
    with open(train_path, "w", encoding="utf-8") as f:
        json.dump(train_data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(train_data)} training examples → {train_path}")

    # ── Validation split ───────────────────────────────────────────────────────
    val_data = [
        {
            "id":       ex["id"],
            "dialogue": ex["dialogue"],
            "summary":  ex["summary"],
        }
        for ex in dataset["validation"]
    ]
    val_path = os.path.join(DATA_DIR, "validation.json")
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(val_data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(val_data)} validation examples  → {val_path}")

    print("\nDone! Your data/ folder now contains:")
    print("  data/train.json")
    print("  data/validation.json")


if __name__ == "__main__":
    download_and_save()