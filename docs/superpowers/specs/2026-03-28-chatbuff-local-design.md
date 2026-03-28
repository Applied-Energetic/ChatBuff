# ChatBuff Local Design

**Date:** 2026-03-28

**Goal:** Rebuild ChatBuff into a local-first web application for continuous speech transcription, rolling conversation analysis, quote recommendation, favorites, and curated quote ingestion.

## Product Positioning

ChatBuff Local is a local-first personal conversation assistant. The browser captures microphone audio, the local Windows host performs transcription and analysis, and the UI continuously recommends relevant quotes for the user to reference during live conversations. Privacy-sensitive processing stays on the local machine. Cloudflare Tunnel is used only as a remote access entry point.

## Scope

### In Scope for V1

- Browser microphone permission and audio capture
- Continuous local transcription
- Transcript persistence by session
- Rolling analysis every 10 seconds over the latest 5 minutes of transcript text
- Local quote retrieval from a vector-backed quote library
- Quote recommendation view as the primary user-facing screen
- Favorites system
- Manual quote import
- Session memory document generation
- Local deployment on Windows with optional Cloudflare Tunnel exposure

### Out of Scope for V1

- Open-ended real-time internet quote search
- Multi-user accounts and auth
- Cross-device sync
- Fine-tuning pipeline
- Speaker diarization
- Automatic unreviewed web ingestion at scale

### Deferred to V2

- Book-title-driven web ingestion with review workflow
- Richer memory compaction policies
- Better recommendation explanations and re-ranking
- More advanced local model orchestration and performance tuning

## System Architecture

The system runs primarily on a single Windows workstation with a local GPU. The browser is only responsible for capture and presentation. Core processing, storage, and retrieval are local.

### Modules

1. **Web UI**
   - Records audio in the browser
   - Displays rolling recommendations, recent transcript snippets, summaries, favorites, and ingestion tools

2. **API Service**
   - Owns session lifecycle, transcript ingestion, recommendation reads, favorites CRUD, and import endpoints
   - Exposes HTTP APIs used by the UI

3. **Local Analysis Worker**
   - Performs periodic analysis every 10 seconds
   - Reads the latest 5 minutes of transcript text
   - Produces summary, topics, keywords, and recommended quotes
   - Creates memory documents

4. **Local Data Layer**
   - Structured store for sessions, transcript chunks, analysis snapshots, memory documents, favorites, and import tasks
   - Vector store for semantic quote retrieval

5. **External Access Layer**
   - Cloudflare Tunnel only
   - No core inference or storage moved to the cloud

## Core Flows

### Continuous Recording and Transcription

When the user starts recording, the UI opens a session and begins capturing audio. Audio is sent in short chunks to the local backend. The backend transcribes the audio locally and stores transcript chunks with timestamps. The UI updates the recent transcript view from stored data rather than from transient client state.

### Rolling Analysis

Every 10 seconds, a local worker fetches the current session's transcript chunks from the last 5 minutes. It summarizes and extracts topics and keywords, retrieves relevant quotes from the local quote library, and stores a fresh analysis snapshot. The UI treats the latest snapshot as the current recommendation state.

### Memory Compaction

Memory is stored at three levels:

- `rolling`: short summary of the active 5-minute window
- `stage`: compressed summary for a longer intermediate period
- `session`: final summary produced when the session ends

This keeps the system usable as transcript volume grows and provides durable context for future iterations.

### Quote Ingestion

V1 supports manual quote import into the local database. V2 adds explicit book-title-driven web ingestion with review before saving into the permanent quote library.

## Data Model

### session

- `id`
- `title`
- `started_at`
- `ended_at`
- `status`
- `source_device`
- `latest_summary`

### transcript_chunk

- `id`
- `session_id`
- `text`
- `start_time`
- `end_time`
- `created_at`
- `confidence`
- `speaker`

### analysis_snapshot

- `id`
- `session_id`
- `window_start`
- `window_end`
- `summary`
- `topics`
- `keywords`
- `mood`
- `recommended_quote_ids`
- `created_at`

### memory_document

- `id`
- `session_id`
- `level`
- `source_range_start`
- `source_range_end`
- `content`
- `created_at`

### quote

- `id`
- `text`
- `author`
- `source_title`
- `source_type`
- `tags`
- `context`
- `origin`
- `created_at`

### favorite_quote

- `id`
- `quote_id`
- `session_id`
- `note`
- `created_at`

### import_task

- `id`
- `book_title`
- `status`
- `query`
- `result_count`
- `started_at`
- `finished_at`
- `error_message`

## UX Structure

The product should no longer center on a dashboard-style operator console. It should prioritize a simple reading and action flow while the user is actively talking with someone.

### Primary Navigation

- `推荐金句`
- `实时记录`
- `我的收藏`
- `书名采集`

### Primary Page: 推荐金句

This is the default landing page and the main interaction surface during live use.

- Recording controls at the top
- Current transcription status
- Latest rolling summary of the past 5 minutes
- Recommended quotes list
- Per-quote rationale
- Favorite action
- Compact recent transcript area as a side panel or collapsible section

### Supporting Pages

- `实时记录`: transcript and analysis timeline for review
- `我的收藏`: saved quotes with search and tag filtering
- `书名采集`: explicit import workflow

## Technical Direction

### Keep

- React + Vite frontend base
- FastAPI backend base
- ChromaDB local vector retrieval path

### Replace or Heavily Refactor

- Current single-file dashboard UI
- Single-purpose suggestion API flow
- Current MVP-oriented service boundaries
- Documentation that no longer matches the repository state

### Recommended Repository Shape

```text
app/
  api/
  core/
  models/
  services/
  workers/
  main.py

frontend/src/
  pages/
  components/
  services/
  hooks/
  store/
```

## Delivery Strategy

The rebuild should be treated as a controlled replacement, not a series of ad hoc edits on top of the current MVP. Preserve only the reusable base pieces and re-establish the domain model, API boundaries, UI structure, and worker flow around the local-first product shape.

## Risks

- Current docs and code are already out of sync
- Some files show encoding corruption and need normalization
- Current frontend is overly concentrated in one large component
- Current backend is too thin for the new workflow and persistence model
- Local inference and transcription choices will need validation on the target machine
- Continuous recording plus periodic analysis introduces background job coordination that does not exist in the current codebase

## Approval State

This design reflects the approved direction from the interactive review:

- Local-first architecture
- Cloudflare only for access
- Rolling 5-minute analysis window
- 10-second analysis interval
- Recommendation page as the primary live-use page
- Memory compaction included in the core design
