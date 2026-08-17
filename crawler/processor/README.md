# Processor Module (Planned)

## 1. Overview
`Storage`에 적재된 Raw Data를 정제, 가공, 분석하여 고부가가치 데이터로 변환하는 모듈입니다.

## 2. Execution Model
두 가지 패턴으로 운영될 수 있습니다:

### A. Batch Mode (with Airflow)
수집(Collector) 작업이 끝난 후, 후행 작업으로 실행됩니다.
- **Workflow**: `DB 조회` -> `결측치 보정` -> `LLM 요약` -> `DB 업데이트`
- **Trigger**: 매일 밤 크롤링 완료 후.

### B. Stream Mode (with Kafka)
실시간성이 중요해질 경우, Kafka Consumer로 동작합니다.
- **Workflow**: `New Data Event` -> `즉시 분석` -> `알림 발송`

## 3. Future Goals
- 첨부파일(PDF) 다운로드 및 OCR 처리.
- 텍스트 요약 및 핵심 이슈 추출 (LLM).
- 데이터 품질 검사 및 모니터링.
