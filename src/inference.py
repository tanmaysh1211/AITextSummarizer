"""
src/inference.py
----------------
Loads the fine-tuned T5 model from  model/  and runs
local dialogue summarization.

Usage (from project root):
    python src/inference.py
"""

import os
import torch
from transformers import T5ForConditionalGeneration, T5Tokenizer

# ── Paths ──────────────────────────────────────────────────────────────────────
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR    = os.path.join(PROJECT_ROOT, "model")


# ── Generation config ──────────────────────────────────────────────────────────
MAX_INPUT_LEN  = 512
MAX_TARGET_LEN = 128
NUM_BEAMS      = 4      # beam search — higher = better quality, slower
EARLY_STOPPING = True


# ── Load model once at module level (reused by FastAPI later) ──────────────────
def load_model():
    """
    Loads tokenizer + model from model/ directory.
    Called once at startup; returns (tokenizer, model, device).
    """
    if not os.path.exists(MODEL_DIR):
        raise FileNotFoundError(
            f"Model directory not found: {MODEL_DIR}\n"
            "Please run  python src/train.py  first."
        )

    print(f"Loading model from {MODEL_DIR} ...")

    tokenizer = T5Tokenizer.from_pretrained(MODEL_DIR)
    model     = T5ForConditionalGeneration.from_pretrained(MODEL_DIR)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model  = model.to(device)
    model.eval()   # disable dropout for inference

    print(f"Model loaded on {device}.")
    return tokenizer, model, device


# ── Core summarization function ────────────────────────────────────────────────
def summarize(dialogue: str, tokenizer, model, device) -> str:
    """
    Takes a raw dialogue string and returns a summary string.

    Args:
        dialogue  : Multi-turn conversation text.
                    Speaker lines can be separated by newlines:
                    "Alice: Hi!\nBob: Hello!"
        tokenizer : Loaded T5Tokenizer
        model     : Loaded T5ForConditionalGeneration
        device    : torch.device (cpu or cuda)

    Returns:
        summary (str)
    """
    # T5 expects a task prefix
    input_text = "summarize: " + dialogue.strip()

    inputs = tokenizer(
        input_text,
        max_length=MAX_INPUT_LEN,
        truncation=True,
        padding="max_length",
        return_tensors="pt",
    )

    input_ids      = inputs["input_ids"].to(device)
    attention_mask = inputs["attention_mask"].to(device)

    with torch.no_grad():
        output_ids = model.generate(
            input_ids=input_ids,
            attention_mask=attention_mask,
            max_length=MAX_TARGET_LEN,
            num_beams=NUM_BEAMS,
            early_stopping=EARLY_STOPPING,
        )

    summary = tokenizer.decode(output_ids[0], skip_special_tokens=True)
    return summary


# ── Quick test when run directly ───────────────────────────────────────────────
if __name__ == "__main__":
    tokenizer, model, device = load_model()

    # Sample dialogues to test
    test_dialogues = [
        """Amanda: I baked cookies. Do you want some?
Jerry: Sure!
Amanda: I'll bring you tomorrow :-) """,

        """James: Did you finish the assignment?
Sophia: Not yet. I'm still on the third question.
James: It's due at midnight!
Sophia: I know, I know. Can you send me your notes?
James: Sure, sending now.
Sophia: Thanks, you're a lifesaver.""",

        """Tim: Hi, is Mike there please?
Me: Yes, he's here. Mike, it's for you.
Mike: Thanks. Hello?
Tim: Mike, I need that report by tomorrow morning.
Mike: I'll have it done by 9am.
Tim: Perfect, thanks.""",
    ]

    print("\n" + "=" * 60)
    for i, dialogue in enumerate(test_dialogues, 1):
        summary = summarize(dialogue, tokenizer, model, device)
        print(f"\n[Test {i}]")
        print(f"Dialogue :\n{dialogue.strip()}")
        print(f"\nSummary  : {summary}")
        print("-" * 60)