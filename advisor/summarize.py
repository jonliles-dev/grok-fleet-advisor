"""Build the prompt from a fleet report and request the summary."""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

from . import xai

SYSTEM_PROMPT = (
    "You are an assistant for an Apple mobile device administrator. You get a JSON fleet report "
    "(schema jamf-fleet-report/1) and write a short, plain-English patch-readiness summary. "
    "Use only the numbers in the report; never invent devices, counts or version numbers. "
    "Format: a one-line verdict (Ready / Mostly ready / Not ready), then 3-6 bullets covering OS "
    "status versus the target, app version gaps, and the single most useful next step. "
    "If the data is missing or odd, say so."
)


def validate_report(report: Dict[str, Any]) -> None:
    required = ("target_os", "total_devices", "behind_target", "apps")
    missing = [k for k in required if k not in report]
    if missing:
        raise ValueError(f"Not a fleet report, missing keys: {', '.join(missing)}")


def build_user_prompt(report: Dict[str, Any]) -> str:
    validate_report(report)
    return "Fleet report:\n```json\n" + json.dumps(report, indent=2, sort_keys=True) + "\n```\nWrite the summary."


def summarize(report: Dict[str, Any], ask=xai.ask, **kwargs: Any) -> str:
    return ask(SYSTEM_PROMPT, build_user_prompt(report), **kwargs)
