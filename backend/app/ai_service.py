from __future__ import annotations

# Wraps the Google Gemini call used to convert metrics into an executive summary.
import os
from typing import Any

import google.generativeai as genai


def generate_summary(data: Any) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    # Configure the SDK once per request using the deployment-provided API key.
    genai.configure(api_key=api_key)

    try:
        response = genai.GenerativeModel(model).generate_content(_build_prompt(data))
    except Exception as exc:
        raise RuntimeError(f"Gemini API request failed: {exc}") from exc

    text = getattr(response, "text", "").strip()
    if not text:
        raise RuntimeError("Gemini API returned no text content.")

    return text


def generate_sales_summary(data: Any) -> str:
    # Backward-compatible alias for earlier callers in the repository.
    return generate_summary(data)


def _build_prompt(data: Any) -> str:
    return (
        "You are an expert business analyst.\n"
        "Convert the following sales statistics into a professional executive summary.\n"
        "Use a concise, polished tone suitable for leadership review.\n"
        "Cover these points clearly:\n"
        "- Quarterly Sales Report Summary\n"
        "- Revenue trends\n"
        "- Best performing region\n"
        "- Business insights\n\n"
        f"Sales statistics:\n{data}"
    )
