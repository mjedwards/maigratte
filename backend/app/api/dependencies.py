from app.clients import HackerNewsClient
from app.services import MetadataCacheService, SummaryService, TaggingService

_cache_service = MetadataCacheService()

def get_hackernews_client() -> HackerNewsClient:
    return HackerNewsClient()


def get_tagging_service() -> TaggingService:
    return TaggingService()


def get_summary_service() -> SummaryService:
    return SummaryService()


def get_cache_service() -> MetadataCacheService:
    return _cache_service
