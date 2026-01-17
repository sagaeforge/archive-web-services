# Storage Module

## 1. Overview
수집된 데이터를 중앙 데이터베이스(PostgreSQL)에 적재하고 관리하는 **API Service**입니다.

## 2. Execution Model
이 모듈은 데이터를 받아줄 준비가 되어 있어야 하므로, **상시 가동(Demon/Service)** 되어야 합니다.

- **Type**: HTTP REST API (FastAPI)
- **Infrastructure**: Docker Container
- **Scalability**: Stateless하므로 트래픽이 늘어나면 여러 컨테이너로 스케일 아웃이 가능합니다.

## 3. key Responsibilities
1.  **Ingestion**: Collector로부터 오는 `POST /projects` 요청 처리.
2.  **Deduplication**: `project_id`를 기준으로 중복 데이터 방지 (Upsert).
3.  **Validation**: 데이터 스키마 검증.
4.  **Access**: 나중에 Processor가 데이터를 가져갈 수 있는 조회 API 제공.

## 4. Setup
- `docker-compose`를 통해 DB와 함께 실행하는 것을 권장합니다.
- 로컬 개발 시: `make run-storage`
