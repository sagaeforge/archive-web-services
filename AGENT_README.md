# Project Agent Guide

이 문서는 AI Agent가 이 프로젝트(`crawler`)를 이해하고 작업을 수행하기 위한 진입점입니다.

## 1. Project Overview
건축/토목/지반 분야의 글로벌 프로젝트 정보를 수집(Collector), 저장(Storage), 가공(Processor)하는 ELT 시스템입니다.

## 2. Directory Structure & Execution Models

### 🟢 Collector (`/collector`)
- **Type**: **Batch Job** (Short-lived)
- **Role**: 데이터 수집 (Scrapy + Playwright)
- **Orchestration**: `Airflow`, `Cron`, `KubernetesJob` 등에 의해 주기적으로 실행되는 것을 목표로 합니다.
- **Key Content**: `src/spiders/` (국가별/사이트별 크롤러)

### 🔵 Storage (`/storage`)
- **Type**: **Long-running Service** (Always-on)
- **Role**: 데이터 저장 및 검증 API (FastAPI + SQLAlchemy)
- **Orchestration**: `Docker Container` 또는 `Kubernetes Deployment`로 상시 구동됩니다. 수집기(Job)들의 데이터를 받아 DB에 적재합니다.

### 🟣 Processor (`/processor`)
- **Type**: **Batch Job** or **Stream Consumer**
- **Role**: 데이터 가공 및 AI 분석 (Pandas + LLM)
- **Orchestration**: 수집이 끝난 후 실행되는 Airflow Task(후처리) 또는 Kafka Consumer로 동작합니다.

## 3. Operational Protocols
- **Mode Switching**: 작업을 시작할 때 `task_boundary`를 통해 명확한 목표를 설정하세요.
- **Documentation**: 중요한 설계 변경이 있을 경우 `docs/` 폴더를 업데이트하세요.
- **Skill Usage**: 반복적인 작업(예: Git 커밋)은 `.agent/skills/` 내의 스킬을 활용하세요.

## 4. Key Commands
- **Run DB Infra**: `cd docker && docker-compose up -d`
- **Run Storage**: `make run-storage`
- **Run Collector**: `make run-collector SPIDER=gebiz`
- **Setup Local Env**: `make setup`
