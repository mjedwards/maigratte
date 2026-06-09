from __future__ import annotations

import json
import logging
from typing import Any

from app.clients import (
    HackerNewsClient,
    HackerNewsClientError,
    OpenAIClient,
    OpenAIClientError,
)
from app.models import DiscussionComment, DiscussionSummaryResult, NormalizedStory
from app.utils.text import plain_text

logger = logging.getLogger(__name__)


class SummaryService:
    def __init__(
        self,
        hn_client: HackerNewsClient | None = None,
        openai_client: OpenAIClient | None = None,
    ) -> None:
        self._hn_client = hn_client or HackerNewsClient()
        self._openai_client = openai_client or OpenAIClient()

    async def summarize_discussion(
        self,
        story: NormalizedStory,
        *,
        max_comments: int = 40,
    ) -> DiscussionSummaryResult:
        comments = await self._fetch_discussion_comments(story, max_comments=max_comments)
        if not comments:
            logger.info(
                "Skipping summary generation for story %s because no usable comments were found.",
                story.id,
            )
            return DiscussionSummaryResult(summary=None)

        if not self._openai_client.is_configured:
            logger.warning(
                "Skipping summary generation for story %s because OpenAI is not configured.",
                story.id,
            )
            return DiscussionSummaryResult(summary=None)

        try:
            payload = await self._openai_client.create_json_completion(
                system_prompt=_build_system_prompt(),
                user_prompt=_build_user_prompt(story, comments),
            )
        except OpenAIClientError as exc:
            logger.warning(
                "OpenAI summary generation failed for story %s: %s",
                story.id,
                exc,
            )
            return DiscussionSummaryResult(summary=None)

        summary = payload.get("summary")
        if not isinstance(summary, str):
            logger.warning(
                "OpenAI summary response for story %s did not contain a string summary.",
                story.id,
            )
            return DiscussionSummaryResult(summary=None)

        normalized_summary = plain_text(summary)
        if not normalized_summary:
            logger.warning(
                "OpenAI summary response for story %s was empty after normalization.",
                story.id,
            )
            return DiscussionSummaryResult(summary=None)

        return DiscussionSummaryResult(summary=normalized_summary)

    async def _fetch_discussion_comments(
        self,
        story: NormalizedStory,
        *,
        max_comments: int,
    ) -> list[DiscussionComment]:
        if story.descendants <= 0:
            logger.info(
                "Story %s has no descendants, so no discussion summary will be generated.",
                story.id,
            )
            return []

        try:
            story_item = await self._hn_client.get_item(story.id)
        except HackerNewsClientError as exc:
            logger.warning(
                "Failed to fetch story %s before summary generation: %s",
                story.id,
                exc,
            )
            return []

        raw_comment_ids = story_item.get("kids")
        if not isinstance(raw_comment_ids, list) or not raw_comment_ids:
            logger.info(
                "Story %s has no comment IDs available for summary generation.",
                story.id,
            )
            return []

        try:
            raw_comments = await self._hn_client.get_comment_tree(raw_comment_ids)
        except HackerNewsClientError as exc:
            logger.warning(
                "Failed to fetch comment tree for story %s: %s",
                story.id,
                exc,
            )
            return []

        comments: list[DiscussionComment] = []
        for raw_comment in raw_comments:
            comment = _normalize_comment(raw_comment)
            if comment is None:
                continue
            comments.append(comment)
            if len(comments) >= max_comments:
                break

        return comments


def _build_system_prompt() -> str:
    return (
        "You summarize Hacker News discussions. "
        "Return JSON only. "
        "Return an object with a single key named 'summary'. "
        "The summary should explain the main topic, key arguments, "
        "community sentiment, technical insights, and major disagreements."
    )


def _build_user_prompt(
    story: NormalizedStory,
    comments: list[DiscussionComment],
) -> str:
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
    comment_payload = [comment.model_dump() for comment in comments]

    return (
        "Summarize this Hacker News discussion for someone deciding whether to read it.\n"
        f"Story: {json.dumps(story_payload)}\n"
        f"Comments: {json.dumps(comment_payload)}"
    )


def _normalize_comment(raw_comment: dict[str, Any]) -> DiscussionComment | None:
    if raw_comment.get("type") != "comment":
        return None
    if raw_comment.get("deleted") or raw_comment.get("dead"):
        return None

    comment_id = raw_comment.get("id")
    if not isinstance(comment_id, int):
        return None

    author = raw_comment.get("by")
    if not isinstance(author, str) or not author.strip():
        author = "[deleted]"

    text = raw_comment.get("text")
    normalized_text = plain_text(text) if isinstance(text, str) and text.strip() else None
    if normalized_text is None:
        return None

    time = raw_comment.get("time")
    normalized_time = time if isinstance(time, int) else None

    depth = raw_comment.get("_depth")
    normalized_depth = depth if isinstance(depth, int) and depth >= 0 else 0

    return DiscussionComment(
        id=comment_id,
        by=author,
        text=normalized_text,
        time=normalized_time,
        depth=normalized_depth,
    )
