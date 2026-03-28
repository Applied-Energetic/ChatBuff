# ChatBuff Local V1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first usable local-first version of ChatBuff with session-based transcript capture, rolling quote recommendations, favorites, manual quote import, and a simplified React UI.

**Architecture:** Keep React/Vite and FastAPI as the top-level app surfaces, but introduce explicit domain models, local persistence, and a background-compatible rolling analysis service. Replace the current MVP suggestion flow with session-oriented APIs and a primary recommendation screen.

**Tech Stack:** React, Vite, FastAPI, Pydantic, local JSON/SQLite-compatible persistence, ChromaDB

---

## File Structure

### Backend

- Modify: `app/main.py`
- Create: `app/core/database.py`
- Create: `app/core/storage.py`
- Create: `app/models/entities.py`
- Create: `app/models/api.py`
- Create: `app/services/session_service.py`
- Create: `app/services/transcript_service.py`
- Create: `app/services/recommendation_service.py`
- Create: `app/services/favorite_service.py`
- Create: `app/services/import_service.py`
- Create: `app/services/memory_service.py`
- Modify: `app/core/rag.py`
- Modify: `app/core/llm.py`

### Frontend

- Modify: `frontend/src/App.jsx`
- Create: `frontend/src/pages/RecommendationsPage.jsx`
- Create: `frontend/src/pages/HistoryPage.jsx`
- Create: `frontend/src/pages/FavoritesPage.jsx`
- Create: `frontend/src/pages/ImportsPage.jsx`
- Create: `frontend/src/components/layout/AppShell.jsx`
- Create: `frontend/src/components/audio/RecorderControls.jsx`
- Create: `frontend/src/components/recommendations/QuoteCard.jsx`
- Create: `frontend/src/components/recommendations/TranscriptPreview.jsx`
- Create: `frontend/src/components/favorites/FavoritesList.jsx`
- Create: `frontend/src/components/imports/ManualImportForm.jsx`
- Create: `frontend/src/services/api.js`
- Modify: `frontend/src/index.css`

### Verification

- Run backend import and smoke tests with Python
- Run frontend production build with npm

## Task 1: Backend Persistence and Domain Models

**Files:**
- Create: `app/core/database.py`
- Create: `app/models/entities.py`
- Create: `app/models/api.py`
- Modify: `app/config.py`

- [ ] Define persistent storage paths and app-level storage helpers.
- [ ] Introduce entity schemas for sessions, transcript chunks, analysis snapshots, memory documents, quotes, favorites, and import tasks.
- [ ] Introduce API schemas separated from storage entities where needed.
- [ ] Add config knobs for local data paths and analysis interval/window defaults.

## Task 2: Session, Transcript, and Memory Services

**Files:**
- Create: `app/services/session_service.py`
- Create: `app/services/transcript_service.py`
- Create: `app/services/memory_service.py`
- Modify: `app/core/database.py`

- [ ] Implement session lifecycle operations.
- [ ] Implement transcript chunk creation and recent-window retrieval.
- [ ] Implement rolling, stage, and session memory persistence helpers.
- [ ] Ensure services are file-backed and usable without external infrastructure.

## Task 3: Recommendation, Favorites, and Manual Import Services

**Files:**
- Create: `app/services/recommendation_service.py`
- Create: `app/services/favorite_service.py`
- Create: `app/services/import_service.py`
- Modify: `app/core/rag.py`
- Modify: `app/core/llm.py`

- [ ] Rework RAG access to query the local quote store.
- [ ] Provide recommendation generation over transcript windows.
- [ ] Add favorites CRUD.
- [ ] Add manual quote import and local quote listing.

## Task 4: FastAPI Route Layer

**Files:**
- Modify: `app/main.py`
- Modify: `app/models/api.py`

- [ ] Replace the old MVP-only routes with session-oriented routes.
- [ ] Add routes for sessions, transcript ingestion, recommendation reads, favorites, and manual imports.
- [ ] Preserve a simple health route.
- [ ] Keep the API simple enough for the React app to consume directly.

## Task 5: Frontend Shell and Navigation

**Files:**
- Create: `frontend/src/components/layout/AppShell.jsx`
- Modify: `frontend/src/App.jsx`
- Modify: `frontend/src/index.css`

- [ ] Replace the current single dashboard entry with a simple shell and page navigation.
- [ ] Establish the simplified visual style oriented around readability and fast live use.
- [ ] Remove dependence on the old cyberpunk dashboard as the primary UI.

## Task 6: Recommendation-Centered Main Page

**Files:**
- Create: `frontend/src/pages/RecommendationsPage.jsx`
- Create: `frontend/src/components/audio/RecorderControls.jsx`
- Create: `frontend/src/components/recommendations/QuoteCard.jsx`
- Create: `frontend/src/components/recommendations/TranscriptPreview.jsx`
- Create: `frontend/src/services/api.js`

- [ ] Build the main page with recording controls, rolling summary, quote recommendations, and recent transcript preview.
- [ ] Add a development-safe fallback for environments without active microphone wiring.
- [ ] Wire favorite actions into the page.

## Task 7: History, Favorites, and Imports Pages

**Files:**
- Create: `frontend/src/pages/HistoryPage.jsx`
- Create: `frontend/src/pages/FavoritesPage.jsx`
- Create: `frontend/src/pages/ImportsPage.jsx`
- Create: `frontend/src/components/favorites/FavoritesList.jsx`
- Create: `frontend/src/components/imports/ManualImportForm.jsx`
- Modify: `frontend/src/services/api.js`

- [ ] Build transcript history and analysis snapshot review UI.
- [ ] Build favorites browsing UI.
- [ ] Build manual quote import UI.

## Task 8: Seed Data Migration and Default Experience

**Files:**
- Modify: `scripts/init_db.py`
- Modify: `app/db/seeds/quotes.json`
- Modify: `app/services/import_service.py`

- [ ] Ensure existing seed quotes remain usable in the new local data model.
- [ ] Provide a simple initialization path for first run.
- [ ] Preserve the local vector retrieval flow.

## Task 9: Verification and Delivery

**Files:**
- Modify: documentation as needed

- [ ] Run backend validation commands.
- [ ] Run frontend build.
- [ ] Fix issues found during verification.
- [ ] Commit with a scoped message.
- [ ] Push the working branch.

## Self-Review

- The plan covers approved V1 scope only.
- Book-title-driven web ingestion is deferred beyond the first code pass.
- Real-time cloud inference remains out of scope.
- The main interaction is centered on quote recommendations, not transcript logs.
