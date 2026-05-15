"""
app/main.py
-----------
FastAPI application for the AI Text Summarizer.

Endpoints:
    GET  /           -> renders index.html (Jinja2 frontend)
    GET  /health     -> model health check
    POST /summarize  -> accepts dialogue JSON, returns summary JSON

Run from project root:
    uvicorn app.main:app --reload
"""

import os
import sys

# Make sure src/ is importable from app/main.py
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.schemas import SummarizeRequest, SummarizeResponse, HealthResponse
from src.inference import load_model, summarize

# ── App setup ──────────────────────────────────────────────────────────────────
app = FastAPI(
    title       = "AI Text Summarizer",
    description = "Fine-tuned T5 model for dialogue summarization (SAMSum)",
    version     = "1.0.0",
)

# ── Static files & templates ───────────────────────────────────────────────────
APP_DIR       = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR    = os.path.join(APP_DIR, "static")
TEMPLATES_DIR = os.path.join(APP_DIR, "templates")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

# ── Load model once at startup ─────────────────────────────────────────────────
tokenizer, model, device = load_model()


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """
    Serves the frontend interface.
    """
    # return templates.TemplateResponse("index.html", {"request": request})
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/health", response_model=HealthResponse)
async def health():
    """
    Quick health check — confirms the model is loaded and ready.
    """
    return HealthResponse(
        status="ok",
        model="t5-fine-tuned-samsum",
        device=str(device),
    )


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize_dialogue(payload: SummarizeRequest):
    """
    Accepts a dialogue string and returns its summary.

    Request body:
        { "dialogue": "Alice: Hi!\\nBob: Hello!" }

    Response body:
        { "summary": "Alice and Bob greet each other.", "dialogue": "..." }
    """
    try:
        result = summarize(payload.dialogue, tokenizer, model, device)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference error: {str(e)}")

    return SummarizeResponse(
        summary  = result,
        dialogue = payload.dialogue,
    )