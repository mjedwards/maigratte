from __future__ import annotations

import asyncio
from typing import Any, Literal

import httpx

from app.core.config import settings

StoryFeedType = Literal["top", "best", "new"]

_FEED_PATHS: dict[StoryFeedType, str] = {
    "top": "/topstories.json",
    "best": "/beststories.json",
    "new": "/newstories.json",
}


class HackerNewsClientError(Exception):
    """Raised when the Hacker News API cannot be queried successfully."""


class HackerNewsClient:
    def __init__(
        self,
        *,
        base_url: str = settings.hackernews_base_url,
        timeout_seconds: float = settings.hackernews_timeout_seconds,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seconds
        self._max_concurrency = settings.hackernews_max_concurrency

    async def get_story_ids(self, story_type: StoryFeedType) -> list[int]:
        data = await self._get_json(_FEED_PATHS[story_type])
        if not isinstance(data, list):
            raise HackerNewsClientError(
                f"Expected a list of story IDs for '{story_type}' stories."
            )

        story_ids = [item for item in data if isinstance(item, int)]
        if len(story_ids) != len(data):
            raise HackerNewsClientError(
                f"Received malformed story IDs for '{story_type}' stories."
            )

        return story_ids

    async def get_item(self, item_id: int) -> dict[str, Any]:
        data = await self._get_json(f"/item/{item_id}.json")
        if not isinstance(data, dict):
            raise HackerNewsClientError(
                f"Expected an object payload for item {item_id}."
            )
        return data

    async def get_items(self, item_ids: list[int]) -> list[dict[str, Any]]:
        semaphore = asyncio.Semaphore(self._max_concurrency)

        async with httpx.AsyncClient(
            base_url=self._base_url,
            timeout=self._timeout,
        ) as client:
            async def fetch_item(item_id: int) -> dict[str, Any]:
                async with semaphore:
                    data = await self._get_json_with_client(client, f"/item/{item_id}.json")
                if not isinstance(data, dict):
                    raise HackerNewsClientError(
                        f"Expected an object payload for item {item_id}."
                    )
                return data

            return await asyncio.gather(*(fetch_item(item_id) for item_id in item_ids))

    async def get_comment_tree(
        self,
        item_ids: list[int],
        *,
        depth: int = 0,
    ) -> list[dict[str, Any]]:
        comments: list[dict[str, Any]] = []
        for item_id in item_ids:
            item = await self.get_item(item_id)
            item["_depth"] = depth
            comments.append(item)

            child_ids = item.get("kids")
            if isinstance(child_ids, list) and child_ids:
                comments.extend(
                    await self.get_comment_tree(child_ids, depth=depth + 1)
                )

        return comments

    async def _get_json(self, path: str) -> Any:
        async with httpx.AsyncClient(
            base_url=self._base_url,
            timeout=self._timeout,
        ) as client:
            return await self._get_json_with_client(client, path)

    async def _get_json_with_client(
        self,
        client: httpx.AsyncClient,
        path: str,
    ) -> Any:
        try:
            response = await client.get(path)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            raise HackerNewsClientError(
                f"Hacker News API returned HTTP {status_code} for '{path}'."
            ) from exc
        except httpx.HTTPError as exc:
            raise HackerNewsClientError(
                f"Failed to reach Hacker News API for '{path}'."
            ) from exc

        try:
            return response.json()
        except ValueError as exc:
            raise HackerNewsClientError(
                f"Hacker News API returned invalid JSON for '{path}'."
            ) from exc
