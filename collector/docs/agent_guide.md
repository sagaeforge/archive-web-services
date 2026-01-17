# Collector Agent Guide

이 문서는 AI 에이전트가 이 모듈을 유지보수하고 확장할 때 참조해야 할 가이드입니다.

## 1. Context
이 모듈(`collector`)은 싱가포르를 시작으로 전 세계 건설/토목 프로젝트 정보를 수집하는 역할을 합니다.
모든 데이터는 `src.items.ProjectItem` 스키마(items.py)에 맞춰 정규화되어야 합니다.

## 2. Key Files
- `src/spiders/singapore/`: 국가별 로직이 분리되어 있습니다.
- `src/items.py`: 데이터 스키마 정의. 새로운 필드가 필요하면 여기서 정의합니다.
- `src/settings.py`: Playwright 설정 및 Throttling 설정이 들어있습니다.

## 3. How to Debug
특정 사이트의 파싱이 실패하면 다음 단계를 따르세요:
1. `scrapy shell "URL"` 명령어로 접근 가능한지 확인 (Scrapy가 차단당했는지 확인)
2. 접근 불가 시 `Playwright` 옵션 확인 (Headless 모드 등)
3. `browser_subagent` 도구를 사용하여 현재 DOM 구조가 변경되었는지 확인 (`target_site_structure.md` 비교)

## 4. Expanding to New Countries
1. `src/spiders/{country_code}/` 폴더 생성
2. `__init__.py` 생성
3. `Spider` 클래스 구현 (ProjectItem 스키마 준수)
4. `implementation_plan.md` 업데이트
