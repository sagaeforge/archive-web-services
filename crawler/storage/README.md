# Storage Module

## 1. Overview
Provides a REST API (FastAPI) to ingest and manage collected construction data in a PostgreSQL database.

## 2. Data Model
The schema has been refactored to separate the **Asset** (Project) from the **Bidding Process** (TenderDetail).

- **Project**: Represents the construction project itself.
    - Fields: `id`, `title`, `agency`, `status` (Awarded, Pending), `contractor`, `value`.
- **TenderDetail**: Represents the specific bidding opportunity state.
    - Fields: `project_id`, `opportunity_status` (Open, Closed), `published_date`, `closing_date`.

## 3. Execution Model
Designed to run as a persistent service.

- **Type**: HTTP REST API (FastAPI)
- **Database**: PostgreSQL (via SQLAlchemy)
- **Infrastructure**: Docker Container

## 4. Key Responsibilities
1.  **Ingestion**: Receives `ProjectItem` objects (nested with `TenderDetailItem`) from Collector.
2.  **Deduplication**: Upserts projects based on `external_reference_id` (Tender No).
3.  **Validation**: Pydantic models ensure data integrity.

## 5. Setup
- **Run with Docker**: `docker-compose up storage`
- **Run Locally**:
  ```bash
  make run-storage
  # or
  uvicorn src.main:app --reload
  ```
