from __future__ import annotations

import json
import logging
import re

from app.clients import OpenAIClient, OpenAIClientError
from app.core.constants import DEFAULT_INTENT_TAG, DEFAULT_TECHNICAL_TAG
from app.core.taxonomy import (
    INTENT_TAG_DEFINITIONS,
    TECHNICAL_TAG_DEFINITIONS,
    validate_intent_tags,
    validate_technical_tags,
)
from app.models import NormalizedStory, StoryClassification

logger = logging.getLogger(__name__)

SHOW_HN_PATTERN = re.compile(r"^\s*(show hn|ask hn|launch hn)\s*:", re.IGNORECASE)


class TaggingService:
    def __init__(self, client: OpenAIClient | None = None) -> None:
        self._client = client or OpenAIClient()

    async def classify_story(
        self,
        story: NormalizedStory,
    ) -> tuple[StoryClassification, bool]:
        if not self._client.is_configured:
            logger.warning(
                "Skipping classification for story %s because OpenAI is not configured.",
                story.id,
            )
            return StoryClassification(), False

        try:
            payload = await self._client.create_json_completion(
                system_prompt=_build_system_prompt(),
                user_prompt=_build_user_prompt(story),
            )
        except OpenAIClientError as exc:
            logger.warning(
                "OpenAI classification failed for story %s: %s",
                story.id,
                exc,
            )
            return StoryClassification(), False

        classification = StoryClassification(
            tags=validate_technical_tags(_coerce_string_list(payload.get("tags"))),
            intentTags=validate_intent_tags(
                _coerce_string_list(
                    payload.get("intentTags", payload.get("intent_tags"))
                )
            ),
        )
        classification = _apply_deterministic_story_rules(story, classification)

        if _is_default_fallback(classification):
            logger.warning(
                "OpenAI classification for story %s resolved to fallback tags. Payload=%s",
                story.id,
                payload,
            )
        else:
            logger.info(
                "OpenAI classification succeeded for story %s. tags=%s intent_tags=%s",
                story.id,
                classification.tags,
                classification.intent_tags,
            )

        return classification, True


def _build_system_prompt() -> str:
    technical_tags = json.dumps(
        [definition.model_dump() for definition in TECHNICAL_TAG_DEFINITIONS]
    )
    intent_tags = json.dumps(
        [definition.model_dump() for definition in INTENT_TAG_DEFINITIONS]
    )

    return (
        "You classify Hacker News stories using a controlled taxonomy. "
        "Return JSON only. "
        "Choose only from the provided tag definitions. "
        "Do not invent tags. "
        "Return an object with keys 'tags' and 'intentTags'. "
        "Each value must be an array of strings.\n"
        f"Allowed technical tags: {technical_tags}\n"
        f"Allowed intent tags: {intent_tags}"
    )


def _build_user_prompt(story: NormalizedStory) -> str:
    story_payload = {
        "id": story.id,
        "title": story.title,
        "by": story.by,
        "url": story.url,
        "text": story.text,
        "score": story.score,
        "descendants": story.descendants,
        "time": story.time,
    }
    return (
        "Classify this Hacker News story. "
        "Pick the smallest useful set of technical and intent tags.\n"
        f"{json.dumps(story_payload)}"
    )


def _coerce_string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def _is_default_fallback(classification: StoryClassification) -> bool:
    return (
        classification.tags == [DEFAULT_TECHNICAL_TAG]
        and classification.intent_tags == [DEFAULT_INTENT_TAG]
    )


def _apply_deterministic_story_rules(
    story: NormalizedStory,
    classification: StoryClassification,
) -> StoryClassification:
    tags = list(classification.tags)

    if SHOW_HN_PATTERN.match(story.title) and "show_hn_launch" not in tags:
        tags.append("show_hn_launch")

    return StoryClassification(
        tags=validate_technical_tags(tags),
        intentTags=classification.intent_tags,
    )
