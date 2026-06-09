from __future__ import annotations

from typing import Any

from app.models.story import NormalizedStory
from app.utils.text import plain_text


class StoryNormalizationError(Exception):
    """Raised when a Hacker News item cannot be normalized into a story."""


def is_story_item(item: dict[str, Any]) -> bool:
    return item.get("type") == "story"


def normalize_story(item: dict[str, Any]) -> NormalizedStory:
    if not is_story_item(item):
        raise StoryNormalizationError("Hacker News item is not a story.")

    story_id = _require_int(item, "id")
    title = _require_non_empty_string(item, "title")
    author = _coerce_string(item.get("by")) or "[deleted]"

    return NormalizedStory(
        id=story_id,
        title=plain_text(title) or title,
        by=author,
        score=_coerce_int(item.get("score"), default=0),
        descendants=_coerce_int(item.get("descendants"), default=0),
        time=_require_int(item, "time"),
        url=_coerce_optional_string(item.get("url")),
        text=plain_text(_coerce_optional_string(item.get("text"))),
    )


def normalize_stories(items: list[dict[str, Any]]) -> list[NormalizedStory]:
    stories: list[NormalizedStory] = []
    for item in items:
        if not is_story_item(item):
            continue
        stories.append(normalize_story(item))
    return stories


def _require_int(item: dict[str, Any], field_name: str) -> int:
    value = _coerce_int(item.get(field_name))
    if value is None:
        raise StoryNormalizationError(
            f"Hacker News story is missing required integer field '{field_name}'."
        )
    return value


def _require_non_empty_string(item: dict[str, Any], field_name: str) -> str:
    value = _coerce_string(item.get(field_name))
    if value is None:
        raise StoryNormalizationError(
            f"Hacker News story is missing required string field '{field_name}'."
        )
    return value


def _coerce_int(value: Any, *, default: int | None = None) -> int | None:
    if isinstance(value, bool):
        return default
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return default
    return default


def _coerce_string(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    normalized = value.strip()
    return normalized or None


def _coerce_optional_string(value: Any) -> str | None:
    return _coerce_string(value)
