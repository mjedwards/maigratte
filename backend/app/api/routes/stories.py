from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import (
    get_cache_service,
    get_hackernews_client,
    get_summary_service,
    get_tagging_service,
)
from app.clients import HackerNewsClient, HackerNewsClientError, StoryFeedType
from app.core.config import settings
from app.models import DiscussionSummaryResult, NormalizedStory, StoryClassification
from app.schemas import StoryDetail, StoryListItem
from app.services import (
    MetadataCacheService,
    StoryNormalizationError,
    SummaryService,
    TaggingService,
    normalize_story,
)

router = APIRouter(prefix="/stories", tags=["stories"])


@router.get("", response_model=list[StoryListItem])
async def get_stories(
    type: StoryFeedType = Query(default="new"),
    limit: int = Query(default=20, ge=1, le=50),
    hn_client: HackerNewsClient = Depends(get_hackernews_client),
    tagging_service: TaggingService = Depends(get_tagging_service),
    cache_service: MetadataCacheService = Depends(get_cache_service),
) -> list[StoryListItem]:
    try:
        story_ids = await hn_client.get_story_ids(type)
        cache_service.set_feed_story_ids(type, story_ids[:limit])
    except HackerNewsClientError as exc:
        cached_story_ids = cache_service.get_feed_story_ids(type)
        if cached_story_ids is None:
            raise HTTPException(
                status_code=502,
                detail="Failed to fetch stories from Hacker News.",
            ) from exc
        story_ids = cached_story_ids[:limit]

    raw_items = await _fetch_story_items(hn_client, story_ids[:limit])
    stories = _normalize_story_items(raw_items)
    if not stories:
        stories = _get_cached_stories(cache_service, story_ids[:limit])
        if not stories:
            raise HTTPException(
                status_code=502,
                detail="No story data is available right now.",
            )

    return await _build_story_list_items(
        stories=stories,
        tagging_service=tagging_service,
        cache_service=cache_service,
    )


@router.get("/{story_id}", response_model=StoryDetail)
async def get_story(
    story_id: int,
    hn_client: HackerNewsClient = Depends(get_hackernews_client),
    tagging_service: TaggingService = Depends(get_tagging_service),
    summary_service: SummaryService = Depends(get_summary_service),
    cache_service: MetadataCacheService = Depends(get_cache_service),
) -> StoryDetail:
    try:
        raw_item = await hn_client.get_item(story_id)
    except HackerNewsClientError as exc:
        story = cache_service.get_story(story_id)
        if story is None:
            raise HTTPException(
                status_code=502,
                detail="Failed to fetch story from Hacker News.",
            ) from exc
    else:
        try:
            story = normalize_story(raw_item)
        except StoryNormalizationError as exc:
            raise HTTPException(
                status_code=404,
                detail="Story was not found or is not a valid Hacker News story.",
            ) from exc
        cache_service.set_story(story)

    classification = await _get_or_create_classification(
        story=story,
        tagging_service=tagging_service,
        cache_service=cache_service,
    )
    summary_result = await _get_or_create_summary(
        story=story,
        summary_service=summary_service,
        cache_service=cache_service,
    )

    return StoryDetail(
        id=story.id,
        title=story.title,
        by=story.by,
        score=story.score,
        descendants=story.descendants,
        time=story.time,
        url=story.url,
        text=story.text,
        tags=classification.tags,
        intentTags=classification.intent_tags,
        summary=summary_result.summary,
    )


async def _fetch_story_items(
    hn_client: HackerNewsClient,
    story_ids: list[int],
) -> list[dict]:
    try:
        return await hn_client.get_items(story_ids)
    except HackerNewsClientError:
        raw_items: list[dict] = []
        for story_id in story_ids:
            try:
                raw_items.append(await hn_client.get_item(story_id))
            except HackerNewsClientError:
                continue
        return raw_items


def _normalize_story_items(raw_items: list[dict]) -> list[NormalizedStory]:
    stories: list[NormalizedStory] = []
    for raw_item in raw_items:
        try:
            stories.append(normalize_story(raw_item))
        except StoryNormalizationError:
            continue
    return stories


def _get_cached_stories(
    cache_service: MetadataCacheService,
    story_ids: list[int],
) -> list[NormalizedStory]:
    stories: list[NormalizedStory] = []
    for story_id in story_ids:
        story = cache_service.get_story(story_id)
        if story is not None:
            stories.append(story)
    return stories


async def _build_story_list_items(
    *,
    stories: list[NormalizedStory],
    tagging_service: TaggingService,
    cache_service: MetadataCacheService,
) -> list[StoryListItem]:
    semaphore = asyncio.Semaphore(settings.openai_classification_max_concurrency)

    async def build_item(story: NormalizedStory) -> StoryListItem:
        cache_service.set_story(story)
        async with semaphore:
            classification = await _get_or_create_classification(
                story=story,
                tagging_service=tagging_service,
                cache_service=cache_service,
            )

        return StoryListItem(
            id=story.id,
            title=story.title,
            by=story.by,
            score=story.score,
            descendants=story.descendants,
            time=story.time,
            url=story.url,
            text=story.text,
            tags=classification.tags,
            intentTags=classification.intent_tags,
        )

    return await asyncio.gather(*(build_item(story) for story in stories))


async def _get_or_create_classification(
    *,
    story: NormalizedStory,
    tagging_service: TaggingService,
    cache_service: MetadataCacheService,
) -> StoryClassification:
    classification = cache_service.get_classification(story.id)
    if classification is not None:
        return classification

    classification, should_cache = await tagging_service.classify_story(story)
    if should_cache:
        cache_service.set_classification(story.id, classification)
    return classification


async def _get_or_create_summary(
    *,
    story: NormalizedStory,
    summary_service: SummaryService,
    cache_service: MetadataCacheService,
) -> DiscussionSummaryResult:
    summary = cache_service.get_summary(story.id)
    if summary is not None:
        return summary

    summary = await summary_service.summarize_discussion(story)
    if summary.summary is not None:
        cache_service.set_summary(story.id, summary)
    return summary
