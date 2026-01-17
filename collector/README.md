# Collector Module

## 1. Overview
웹사이트에서 원본 데이터를 수집하는 모듈입니다. Scrapy 프레임워크를 기반으로 하며, 독립적인 **Batch Job**으로 실행되도록 설계되었습니다.

## 2. Execution Model
이 모듈은 상시 떠있는 서버가 아닙니다. **Airflow DAG**나 **Cron** 스케줄러에 의해 트리거되어야 합니다.

- **Input**: `scrapy crawl` 명령어 + 인자 (Target Site)
- **Output**: 추출된 데이터를 `Storage API`로 전송 (Fire-and-forget)
- **Lifecycle**: 시작 -> 크롤링 -> 데이터 전송 -> 종료

## 3. Integration with Airflow
추후 Airflow 도입 시 다음과 같은 `BashOperator` 또는 `KubernetesPodOperator`로 구성됩니다.

```python
# Airflow DAG Example
scrape_gebiz = BashOperator(
    task_id='scrape_gebiz',
    bash_command='cd /opt/crawler/collector && scrapy crawl gebiz'
)
```

## 4. Key Files
- `src/spiders/`: 실제 크롤링 로직이 담긴 스파이더 코드.
- `src/pipelines.py`: 추출된 아이템을 Storage API로 전송하는 로직.
- `docs/`: 타겟 사이트(Dom 구조) 분석 문서.
