"""
Murshed backend.

Routes:
  GET  /            -> the dashboard (bundle injected at serve time)
  GET  /api/bundle  -> the computed bundle as JSON
  POST /api/chat    -> grounded, verified chat turn
                       body: {"messages": [{"role","content"}, ...]}
                       returns: {"reply", "status", "checks"}

The Anthropic key stays server-side. The browser never sees it.
"""
import json
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from .engine.export import build_bundle, ground_truth_vars
from .llm.prompts import build_system_prompt
from .llm import client as llm
from .llm.verify import verify

load_dotenv()

APP_DIR = Path(__file__).parent
STATIC = APP_DIR / "static"
DATA_DIR = APP_DIR.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Murshed")

# build the bundle once at startup; also write it to disk for the render pipeline
BUNDLE = build_bundle()
(DATA_DIR / "bundle.json").write_text(json.dumps(BUNDLE, indent=2), encoding="utf-8")

# system prompt + verification namespace are derived from the bundle
SYSTEM_PROMPT = build_system_prompt(BUNDLE)
GT_VARS = ground_truth_vars()

# the dashboard template carries a /*BUNDLE*/ placeholder we fill at serve time
# encoding="utf-8" is required: without it, Windows reads the file as cp1252 and
# mangles −, —, ·, ✓ and the icon glyphs into mojibake.
_INDEX_TEMPLATE = (STATIC / "index.html").read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
def dashboard():
    return _INDEX_TEMPLATE.replace("/*BUNDLE*/", json.dumps(BUNDLE))


@app.get("/api/bundle")
def bundle():
    return JSONResponse(BUNDLE)


class ChatBody(BaseModel):
    messages: list  # [{"role": "user"|"assistant", "content": str}, ...]


@app.post("/api/chat")
def chat(body: ChatBody):
    # keep only the fields the SDK expects
    msgs = [{"role": m["role"], "content": m["content"]}
            for m in body.messages if m.get("role") in ("user", "assistant")]
    if not msgs:
        return JSONResponse({"error": "no messages"}, status_code=400)
    try:
        raw = llm.complete(SYSTEM_PROMPT, msgs)
    except Exception as e:
        return JSONResponse(
            {"reply": "I couldn't reach the analysis service just now. "
                      "The dashboard figures are still live — please try again in a moment.",
             "status": "unverified", "checks": [], "error": str(e)},
            status_code=200,
        )
    result = verify(raw, GT_VARS)
    return JSONResponse(result)


@app.get("/healthz")
def healthz():
    return {"ok": True, "model": llm.MODEL, "projects": len(BUNDLE["projects"]),
            "snapshot": BUNDLE["meta"]["label"]}
