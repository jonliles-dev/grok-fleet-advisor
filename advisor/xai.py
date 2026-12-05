"""A tiny xAI (Grok) API client. The API is OpenAI-compatible; we use plain HTTPS via requests."""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import requests

DEFAULT_BASE_URL = "https://api.x.ai/v1"
DEFAULT_MODEL = "grok-4.7"  # verified against xAI docs on 2026-12-05; override with XAI_MODEL


class XaiError(RuntimeError):
    pass


def extract_text(body: Dict[str, Any]) -> str:
    """Pull the assistant text out of either a Responses API or a Chat Completions response."""
    if isinstance(body.get("output_text"), str):
        return body["output_text"].strip()
    parts: List[str] = []
    for item in body.get("output") or []:
        if item.get("type") == "message":
            for c in item.get("content") or []:
                if c.get("type") in ("output_text", "text") and c.get("text"):
                    parts.append(c["text"])
    if parts:
        return "".join(parts).strip()
    choices = body.get("choices")
    if choices:
        return (choices[0].get("message", {}).get("content") or "").strip()
    raise XaiError("Response contained no text")


def ask(
    system: str,
    user: str,
    api_key: Optional[str] = None,
    model: Optional[str] = None,
    base_url: Optional[str] = None,
    style: Optional[str] = None,
    session: Optional[requests.Session] = None,
    timeout: float = 120.0,
) -> str:
    api_key = api_key or os.environ.get("XAI_API_KEY", "")
    if not api_key:
        raise XaiError("XAI_API_KEY is not set")
    model = model or os.environ.get("XAI_MODEL", DEFAULT_MODEL)
    base = (base_url or os.environ.get("XAI_BASE_URL", DEFAULT_BASE_URL)).rstrip("/")
    style = style or os.environ.get("XAI_API_STYLE", "responses")
    http = session or requests

    if style == "chat":
        url = f"{base}/chat/completions"
        payload = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    elif style == "responses":
        url = f"{base}/responses"
        payload = {"model": model, "input": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    else:
        raise XaiError(f"Unknown XAI_API_STYLE {style!r} (use 'responses' or 'chat')")

    resp = http.post(url, json=payload, headers={"Authorization": f"Bearer {api_key}"}, timeout=timeout)
    if resp.status_code != 200:
        raise XaiError(f"xAI API returned HTTP {resp.status_code}")
    return extract_text(resp.json())
