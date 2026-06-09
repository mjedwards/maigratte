# Hacker News AI Discovery Platform

This project is a small full-stack web application for browsing Hacker News with AI-generated tags and discussion summaries.

## What It Does

- Browse `new`, `top`, and `best` Hacker News stories
- Filter stories by technical tags and intent tags
- Open a story detail modal with:
  - story metadata
  - outbound link
  - AI-generated discussion summary
- Use deterministic tagging rules for `Show HN`, `Ask HN`, and `Launch HN`
- Cache story metadata, tags, and summaries in memory during the backend process lifetime

## Tech Stack

- Frontend: React, TypeScript, Vite, React Query
- Backend: FastAPI, HTTPX, OpenAI Python SDK
- Infra: Docker Compose

## Requirements

To run the app you need:

- Docker and Docker Compose
- An OpenAI API key with billing enabled

## Environment Configuration

### Backend

Copy `backend/.env.example` to `backend/.env` and update the values:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini
```

Optional backend settings:

```env
CORS_ORIGINS=http://localhost:5173
HACKERNEWS_TIMEOUT_SECONDS=10
HACKERNEWS_MAX_CONCURRENCY=10
OPENAI_CLASSIFICATION_MAX_CONCURRENCY=4
```

### Frontend

`frontend/.env.local` is included and points the frontend at the local backend:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Run With Docker

From the repo root:

```bash
docker compose up --build
```

Then open:

- Frontend: [http://localhost:5173](http://localhost:5173)
- Backend docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Run Without Docker

### Backend

From `backend/`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

From `frontend/`:

```bash
npm install
npm run dev
```

## What Works

- Feed browsing for `new`, `top`, and `best`
- AI tag generation with controlled taxonomy
- AI summary generation for stories with comments
- Client-side filtering by generated tags
- Story detail modal with shareable URL state
- Docker Compose startup for frontend and backend together

## Known Limitations

- Caching is in-memory only, so restarting the backend loses warm results
- First-time uncached requests are slower because they still require live Hacker News and OpenAI calls
- Comment summarization is synchronous on modal open
- No background jobs or persistent datastore

## Tradeoffs

- Used a controlled taxonomy instead of free-form tags to keep filtering predictable
- Kept the cache simple and in-memory to stay within assessment scope
- Prioritized product flow and readability over production-hardening
- Added bounded concurrency to reduce cold-start latency without introducing a queue or worker system

## AI Usage

AI was used during implementation for:

- code generation and refactoring
- API and UI scaffolding
- debugging iteration
- copy and README drafting

The application itself also uses OpenAI at runtime for:

- story classification
- discussion summarization

## With More Time

- Persist cache results in a database or file-backed store
- Add background pre-processing for top/new/best feeds
- Improve frontend loading states and skeletons
- Add tests for backend classification and summary flows
- Add better observability around OpenAI latency and failures
