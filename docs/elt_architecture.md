# System Architecture: ELT Data Pipeline

본 프로젝트는 수집된 원본 데이터를 즉시 저장소에 적재(Load)하고, 추후 가공(Transform)하는 **ELT (Extract-Load-Transform)** 방식을 채택하고 있습니다.

## 1. Data Flow Overview

```mermaid
sequenceDiagram
    participant Web as Target Websites (GeBIZ/LTA/PUB)
    participant Scrapy as Collector (Scrapy)
    participant Pipeline as CollectorPipeline
    participant API as Storage Service (FastAPI)
    participant DB as Database (SQLite)

    Web->>Scrapy: HTML/JSON (Extract)
    Scrapy->>Scrapy: Parse Items (ProjectItem)
    Scrapy->>Pipeline: Pass Item
    Pipeline->>API: HTTP POST /projects (Load)
    API->>DB: Upsert (Insert or Update)
    Note right of DB: Raw Data Stored
```

## 2. Component Roles

### 2.1 Collector (Extract & Push)
- **Role**: 웹사이트에서 비정형 데이터를 수집하여 정형화된 스키마(`ProjectItem`)로 변환.
- **Mechanism**: `spiders`가 크롤링을 수행하고, `pipelines.py`에서 데이터를 `Storage API`로 전송.
- **Key File**: `collector/src/pipelines.py`
  ```python
  # Pipeline sends data immediately to Storage
  requests.post(self.api_url, json=data)
  ```

### 2.2 Storage (Load & Persistence)
- **Role**: 들어오는 데이터를 검증하고 데이터베이스에 영구 저장.
- **Mechanism**: `FastAPI` 엔드포인트가 데이터를 받아 `SQLAlchemy`를 통해 DB에 저장. 중복된 `project_id`가 있으면 업데이트(Upsert) 수행.
- **Key File**: `storage/src/main.py`

### 2.3 Processor (Transform - Future)
- **Role**: 저장된 Raw Data(특히 텍스트, 첨부파일 링크)를 분석하여 심화 정보 추출.
- **Note**: 현재 단계에서는 구현되지 않았으나, DB에 적재된 데이터를 조회(`GET /projects`)하여 가공 후 다시 업데이트하는 구조로 설계됨.

## 3. Why ELT?
- **Stability**: 수집(Extract)과 저장(Load)을 단순화하여 수집 실패 확률을 낮춤.
- **Scalability**: 수집기(`Collector`)와 저장소(`Storage`)가 HTTP 통신으로 분리되어 있어, 수집기를 여러 대 띄우거나 분산 환경에서 운영하기 용이함.
- **Flexibility**: 원본 데이터를 먼저 다 저장해두므로, 가공 로직(`Transform`)이 바뀌어도 언제든 다시 가공할 수 있음.
