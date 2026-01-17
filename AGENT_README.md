# Project Agent Guide

이 문서는 AI Agent가 이 프로젝트(`crawler`)를 이해하고 작업을 수행하기 위한 진입점입니다.

## 1. Project Overview
건축/토목/지반 분야의 글로벌 프로젝트 정보를 수집(Collector), 저장(Storage), 가공(Processor)하는 ELT 시스템입니다.

## 2. Directory Structure
- **Collector (`/collector`)**: 데이터 수집 (Scrapy + Playwright)
  - `src/spiders/`: 국가별/사이트별 크롤러
  - `docs/`: 타겟 사이트 분석 문서
- **Storage (`/storage`)**: 데이터 저장 API (FastAPI + SQLAlchemy)
  - `src/models/`: DB 스키마
  - `.env`: DB 연결 설정 (SQLite/PostgreSQL)
- **Processor (`/processor`)**: 데이터 가공 (Pandas + AI)
  - *Comming Soon*

## 3. Operational Protocols
- **Mode Switching**: 작업을 시작할 때 `task_boundary`를 통해 명확한 목표를 설정하세요.
- **Documentation**: 중요한 설계 변경이 있을 경우 `docs/` 폴더를 업데이트하세요.
- **Skill Usage**: 반복적인 작업(예: Git 커밋)은 `.agent/skills/` 내의 스킬을 활용하세요.

## 4. Key Commands
- **Run Infrastructure**: `docker-compose up -d` (Storage + DB)
- **Run Storage (Manual)**: `make run-storage`
- **Run Collector**: `make run-collector SPIDER=gebiz`
- **Setup Local Env**: `make setup`
