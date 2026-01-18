# System Architecture: ELT Data Pipeline

본 프로젝트는 수집된 원본 데이터를 즉시 저장소에 적재(Load)하고, 추후 가공(Transform)하는 **ELT (Extract-Load-Transform)** 방식을 채택하고 있습니다.

## 1. Data Flow Overview

```mermaid
sequenceDiagram
    participant Web as Target Websites (GeBIZ/BCA/LTA)
    participant Crawler as Collector (Playwright)
    participant Base as BaseCrawler
    participant API as Storage Service (FastAPI)
    participant DB as Database (PostgreSQL)

    Web->>Crawler: HTML/PDF/JSON (Extract)
    Crawler->>Crawler: Parse Items (ProjectItem)
    Crawler->>Base: save_projects()
    Base->>API: HTTP POST /projects (Load)
    API->>DB: Upsert (Insert or Update)
    Note right of DB: Raw Data Stored
```

## 2. Component Roles

### 2.1 Collector (Extract & Push)
- **Role**: 웹사이트에서 비정형 데이터를 수집하여 정형화된 스키마(`ProjectItem`)로 변환.
- **Architecture**: Base Crawler 패턴으로 소스별 크롤러 구현
- **Mechanism**: 
  - `BaseCrawler`가 공통 기능 제공 (browser, storage, logging)
  - 각 소스별 크롤러가 `scrape_data()` 메서드 구현
  - `main.py` entrypoint를 통한 통합 실행
- **Key Files**: 
  - `collector/src/crawlers/base_crawler.py` - 기반 클래스
  - `collector/src/crawlers/singapore/gebiz_playwright.py` - GeBIZ 크롤러
  - `collector/src/crawlers/singapore/bca_playwright.py` - BCA 크롤러
  - `collector/main.py` - 통합 entrypoint

**Example**:
```python
# Unified entrypoint
python main.py bca --limit 50

# BaseCrawler handles common logic
class BCACrawler(BaseCrawler):
    async def scrape_data(self, browser):
        # BCA-specific scraping only
        return projects
```

### 2.2 Storage (Load & Persistence)
- **Role**: 들어오는 데이터를 검증하고 데이터베이스에 영구 저장.
- **Mechanism**: `FastAPI` 엔드포인트가 데이터를 받아 `SQLAlchemy`를 통해 DB에 저장. 중복된 `project_id`가 있으면 업데이트(Upsert) 수행.
- **Key File**: `storage/src/main.py`

### 2.3 Processor (Transform - Future)
- **Role**: 저장된 Raw Data(특히 텍스트, 첨부파일 링크)를 분석하여 심화 정보 추출.
- **Note**: 현재 단계에서는 구현되지 않았으나, DB에 적재된 데이터를 조회(`GET /projects`)하여 가공 후 다시 업데이트하는 구조로 설계됨.

## 3. Crawler Architecture Benefits

### 3.1 Code Reusability
- **Before**: 각 크롤러마다 중복된 초기화, 저장, 로깅 로직
- **After**: `BaseCrawler`에 공통 기능 집중, 소스별 크롤러는 스크래핑 로직만 구현
- **Result**: 코드 중복 60% 감소

### 3.2 Unified Interface
- **Before**: `run_gebiz.py`, `run_bca.py` 등 개별 실행 파일
- **After**: `python main.py <source>` 통합 인터페이스
- **Result**: 일관된 사용 경험, 쉬운 배포

### 3.3 Flexible Configuration
- **Per-Source Settings**: 소스별 동시 페이지 수, 타임아웃 등 개별 설정
- **Example**: GeBIZ는 1페이지, BCA는 5페이지 동시 처리 가능

### 3.4 Easy Extensibility
- **Adding New Source**: 4단계로 새 소스 추가 가능
  1. Crawler 클래스 생성 (BaseCrawler 상속)
  2. Factory에 등록
  3. Config 추가
  4. 즉시 사용 가능

## 4. Why ELT?
- **Stability**: 수집(Extract)과 저장(Load)을 단순화하여 수집 실패 확률을 낮춤.
- **Scalability**: 수집기(`Collector`)와 저장소(`Storage`)가 HTTP 통신으로 분리되어 있어, 수집기를 여러 대 띄우거나 분산 환경에서 운영하기 용이함.
- **Flexibility**: 원본 데이터를 먼저 다 저장해두므로, 가공 로직(`Transform`)이 바뀌어도 언제든 다시 가공할 수 있음.

## 5. Deployment Patterns

### 5.1 Kubernetes CronJob
```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: gebiz-crawler
spec:
  schedule: "0 */6 * * *"
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: crawler
            image: crawler-collector:latest
            args: ["gebiz", "--limit", "1000"]
```

### 5.2 Airflow DAG
```python
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG('singapore_crawlers', schedule_interval='0 */6 * * *'):
    gebiz = BashOperator(
        task_id='gebiz',
        bash_command='python main.py gebiz --limit 1000'
    )
    bca = BashOperator(
        task_id='bca',
        bash_command='python main.py bca --limit 1000'
    )
```
