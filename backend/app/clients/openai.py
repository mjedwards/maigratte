from __future__ import annotations

import json
from typing import Any

from openai import AsyncOpenAI, OpenAIError

from app.core.config import settings


class OpenAIClientError(Exception):
    """Raised when the OpenAI API request fails or returns invalid data."""


class OpenAIClient:
    def __init__(
        self,
        *,
        api_key: str | None = settings.openai_api_key,
        model: str | None = settings.openai_model,
    ) -> None:
        self._api_key = api_key
        self._model = model

    @property
    def is_configured(self) -> bool:
        return bool(self._api_key and self._model)

    async def create_json_completion(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> dict[str, Any]:
        if not self.is_configured:
            raise OpenAIClientError(
                "OpenAI client is not configured. Set OPENAI_API_KEY and OPENAI_MODEL."
            )

        client = AsyncOpenAI(api_key=self._api_key)

        try:
            response = await client.chat.completions.create(
                model=self._model,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except OpenAIError as exc:
            raise OpenAIClientError(f"OpenAI request failed: {exc}") from exc

        try:
            content = response.choices[0].message.content
        except (AttributeError, IndexError) as exc:
            raise OpenAIClientError("OpenAI response was missing message content.") from exc

        if not content:
            raise OpenAIClientError("OpenAI response returned empty message content.")

        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise OpenAIClientError("OpenAI response was not valid JSON.") from exc

        if not isinstance(payload, dict):
            raise OpenAIClientError("OpenAI response JSON must be an object.")

        return payload
