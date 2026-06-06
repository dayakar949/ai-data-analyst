"""Central AI client helper for Groq-powered features and graceful fallback."""

from __future__ import annotations

from groq import Groq
from typing import Any


class AIStatus:
    CONNECTED = "🟢 AI Connected"
    TEMPORARY = "🟡 AI Temporarily Unavailable"
    QUOTA = "🔴 AI Quota Reached"
    NOT_CONFIGURED = "⚪ AI Not Configured"


class AIResponse:
    def __init__(self, text: str, status: str) -> None:
        self.text = text
        self.status = status


class GroqClient:
    """Groq client with model fallback and status handling."""

    DEFAULT_MODEL = "llama-3.3-70b-versatile"
    
    AVAILABLE_MODELS = [
        "llama-3.3-70b-versatile",
        "deepseek-r1-distill-llama-70b",
        "llama-3.1-8b-instant",
    ]

    def __init__(self, api_key: str, model: str | None = None) -> None:
        self.api_key = api_key
        self.model = model or self.DEFAULT_MODEL
        self.status = AIStatus.NOT_CONFIGURED

    def _normalize_error(self, error: Exception) -> str:
        message = str(error).lower()
        if "quota" in message or "limit" in message or "rate" in message:
            return AIStatus.QUOTA
        if "authentication" in message or "invalid" in message or "unauthorized" in message:
            return AIStatus.NOT_CONFIGURED
        if "timeout" in message or "network" in message or "connection" in message:
            return AIStatus.TEMPORARY
        return AIStatus.TEMPORARY

    def generate(self, prompt: str, **kwargs: Any) -> AIResponse:
        if not self.api_key:
            return AIResponse("", AIStatus.NOT_CONFIGURED)

        try:
            client = Groq(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=kwargs.get("temperature", 0.3),
                max_tokens=kwargs.get("max_tokens", 4096),
            )
            self.status = AIStatus.CONNECTED
            return AIResponse(response.choices[0].message.content.strip(), AIStatus.CONNECTED)
        except Exception as error:
            error_status = self._normalize_error(error)
            self.status = error_status
            return AIResponse("", error_status)


def clean_model_output(text: str) -> str:
    text = text.strip()
    if text.startswith("```json"):
        text = text.replace("```json", "").replace("```", "").strip()
    elif text.startswith("```"):
        text = text.replace("```", "").strip()
    return text
