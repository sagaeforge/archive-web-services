# Construction & Civil Engineering Data System

건축, 토목, 지반 관련 자료를 수집, 저장, 가공하는 시스템입니다.

## Project Structure

시스템은 3개의 독립적인 모듈로 구성되어 있습니다:

- **`collector/`**: 데이터 수집기 (Crawlers, Scrapers)
- **`storage/`**: 데이터 저장소 및 인터페이스 (DB, API)
- **`processor/`**: 데이터 가공기 (Transformers, Analyzers)

## Getting Started

각 디렉토리의 `README.md`를 참조하여 개별 모듈을 설정하세요.

## Architecture

```mermaid
graph LR
    A[Collector] -->|Raw Data| B(Storage)
    B -->|Query Raw| C[Processor]
    C -->|Processed Data| B
```
