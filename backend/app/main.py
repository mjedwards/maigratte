import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import stories
from app.core.config import settings

logger = logging.getLogger(__name__)

app = FastAPI(title="HN AI Discovery API")
origins = [origin.strip() for origin in settings.cors_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def log_runtime_config() -> None:
    logger.info(
        "Runtime config loaded: openai_api_key_set=%s openai_model=%s cors_origins=%s",
        bool(settings.openai_api_key),
        settings.openai_model,
        settings.cors_origins,
    )


@app.get("/healthz")
def health_check():
    return {"status": "ok"}


app.include_router(stories.router)
