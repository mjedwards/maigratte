from __future__ import annotations

from datetime import datetime, timezone

from app.core.config import settings
from app.models import (
    DiscussionSummaryCacheEntry,
    DiscussionSummaryResult,
    NormalizedStory,
    StoryClassification,
    StoryClassificationCacheEntry,
)
from app.clients.hackernews import StoryFeedType


class StoryCacheEntry:
    def __init__(self, story: NormalizedStory) -> None:
        self.story = story
        self.created_at = datetime.now(timezone.utc)


class StoryFeedCacheEntry:
    def __init__(self, story_ids: list[int]) -> None:
        self.story_ids = story_ids
        self.created_at = datetime.now(timezone.utc)


class MetadataCacheService:
    def __init__(self, *, model_version: str | None = settings.openai_model) -> None:
        self._model_version = model_version
        self._classification_cache: dict[int, StoryClassificationCacheEntry] = {}
        self._summary_cache: dict[int, DiscussionSummaryCacheEntry] = {}
        self._story_cache: dict[int, StoryCacheEntry] = {}
        self._feed_cache: dict[StoryFeedType, StoryFeedCacheEntry] = {}

    def get_classification(self, story_id: int) -> StoryClassification | None:
        entry = self._classification_cache.get(story_id)
        if entry is None:
            return None
        return entry.classification

    def set_classification(
        self,
        story_id: int,
        classification: StoryClassification,
    ) -> StoryClassificationCacheEntry:
        entry = StoryClassificationCacheEntry(
            story_id=story_id,
            classification=classification,
            modelVersion=self._model_version,
        )
        self._classification_cache[story_id] = entry
        return entry

    def get_classification_entry(
        self,
        story_id: int,
    ) -> StoryClassificationCacheEntry | None:
        return self._classification_cache.get(story_id)

    def get_summary(self, story_id: int) -> DiscussionSummaryResult | None:
        entry = self._summary_cache.get(story_id)
        if entry is None:
            return None
        return entry.summary

    def set_summary(
        self,
        story_id: int,
        summary: DiscussionSummaryResult,
    ) -> DiscussionSummaryCacheEntry:
        entry = DiscussionSummaryCacheEntry(
            story_id=story_id,
            summary=summary,
            modelVersion=self._model_version,
        )
        self._summary_cache[story_id] = entry
        return entry

    def get_summary_entry(self, story_id: int) -> DiscussionSummaryCacheEntry | None:
        return self._summary_cache.get(story_id)

    def get_story(self, story_id: int) -> NormalizedStory | None:
        entry = self._story_cache.get(story_id)
        if entry is None:
            return None
        return entry.story

    def set_story(self, story: NormalizedStory) -> StoryCacheEntry:
        entry = StoryCacheEntry(story)
        self._story_cache[story.id] = entry
        return entry

    def set_feed_story_ids(
        self,
        story_type: StoryFeedType,
        story_ids: list[int],
    ) -> StoryFeedCacheEntry:
        entry = StoryFeedCacheEntry(story_ids)
        self._feed_cache[story_type] = entry
        return entry

    def get_feed_story_ids(self, story_type: StoryFeedType) -> list[int] | None:
        entry = self._feed_cache.get(story_type)
        if entry is None:
            return None
        return entry.story_ids

    def clear(self) -> None:
        self._classification_cache.clear()
        self._summary_cache.clear()
        self._story_cache.clear()
        self._feed_cache.clear()
