---
name: run_services
description: Manages project services (storage, crawlers) using Makefile commands.
---

# Run Services Skill

이 스킬은 프로젝트의 다양한 서비스를 실행하고 관리하기 위한 표준화된 방법을 제공합니다.

## Available Services

### 1. Storage API Server
데이터 저장 및 검증을 위한 FastAPI 서버

### 2. Crawlers
데이터 수집을 위한 Playwright 기반 크롤러들

## Prerequisites

모든 서비스를 실행하기 전에 환경 설정이 필요합니다:

```bash
# 1. 가상환경 생성 및 의존성 설치
make setup

# 2. 설치 확인
./venv/bin/python --version
./venv/bin/playwright --version
```

## Service Management Commands

### Setup Environment

**초기 설정 (최초 1회)**
```bash
make setup
```

이 명령은:
- Python 가상환경 생성
- collector 및 storage 의존성 설치
- ruff (linter/formatter) 설치
- Playwright 브라우저 (Chromium) 설치

### Run Storage API

**Storage 서버 실행**
```bash
make run-storage
```

**특징:**
- FastAPI 서버가 `http://localhost:8000`에서 실행
- `--reload` 모드로 코드 변경 시 자동 재시작
- API 문서: `http://localhost:8000/docs`

**확인:**
```bash
# Health check
curl http://localhost:8000/health

# API 문서 확인
open http://localhost:8000/docs
```

**중지:**
- `Ctrl+C`로 서버 중지

### Run Crawlers

#### 1. Production Run (데이터 저장)

**기본 실행:**
```bash
# BCA 크롤러 실행
make run-crawler SOURCE=bca

# GeBIZ 크롤러 실행
make run-crawler SOURCE=gebiz

# 제한된 수량으로 실행
make run-crawler SOURCE=bca LIMIT=50
```

**브라우저 UI 모드 (디버깅):**
```bash
make run-crawler SOURCE=bca LIMIT=10 HEADLESS=false
```

#### 2. Test Run (Dry-run 모드)

**테스트 실행 (저장 없음):**
```bash
# BCA 크롤러 테스트
make test-crawler SOURCE=bca

# GeBIZ 크롤러 테스트
make test-crawler SOURCE=gebiz
```

**특징:**
- 10개 항목으로 제한
- 실제 저장 없이 데이터 수집만 테스트
- 빠른 검증에 유용

### Code Quality

**Lint 체크:**
```bash
make lint
```

**자동 포맷팅:**
```bash
make format
```

## Common Workflows

### Workflow 1: 전체 시스템 시작

```bash
# Terminal 1: Storage 서버 실행
make run-storage

# Terminal 2: 크롤러 테스트
make test-crawler SOURCE=bca

# Terminal 2: 실제 데이터 수집
make run-crawler SOURCE=bca LIMIT=100
```

### Workflow 2: 개발 및 테스트

```bash
# 1. 코드 수정 후 포맷팅
make format

# 2. Lint 체크
make lint

# 3. 테스트 실행
make test-crawler SOURCE=bca

# 4. 실제 실행 (소량)
make run-crawler SOURCE=bca LIMIT=10
```

### Workflow 3: 모든 크롤러 실행

```bash
# Storage 서버가 실행 중인지 확인
curl http://localhost:8000/health

# 각 크롤러 순차 실행
make run-crawler SOURCE=gebiz LIMIT=100
make run-crawler SOURCE=bca LIMIT=100
```

## Direct Python Commands

Makefile 대신 직접 Python 명령어 사용:

```bash
# Storage 서버
cd storage
../venv/bin/uvicorn src.main:app --reload

# Crawler
cd collector
../venv/bin/python main.py bca --limit 50
../venv/bin/python main.py gebiz --dry-run
../venv/bin/python main.py all --limit 100
```

## Environment Variables

필요한 경우 환경 변수 설정:

```bash
# Storage API URL (기본값: http://localhost:8000)
export STORAGE_API_URL="http://localhost:8000"

# Database URL (기본값: SQLite)
export DATABASE_URL="postgresql://user:pass@localhost/dbname"
```

## Troubleshooting

### Storage 서버가 시작되지 않음

```bash
# 포트 확인
lsof -i :8000

# 의존성 재설치
./venv/bin/pip install -r storage/requirements.txt
```

### Crawler 실행 오류

```bash
# Playwright 브라우저 재설치
./venv/bin/playwright install chromium

# 의존성 재설치
./venv/bin/pip install -r collector/requirements.txt
```

### 가상환경 문제

```bash
# 가상환경 삭제 및 재생성
rm -rf venv
make setup
```

## Best Practices

1. **항상 Storage 먼저 실행**: 크롤러를 실행하기 전에 Storage API가 실행 중인지 확인
2. **테스트 먼저**: 새로운 크롤러나 변경사항은 `make test-crawler`로 먼저 테스트
3. **제한된 실행**: 처음에는 `LIMIT` 옵션으로 소량 데이터만 수집
4. **로그 확인**: 크롤러 실행 중 로그를 주의깊게 확인
5. **정기적인 Lint**: 코드 변경 후 `make lint`로 코드 품질 유지

## Quick Reference

| Command | Description | Example |
|---------|-------------|---------|
| `make setup` | 초기 환경 설정 | `make setup` |
| `make run-storage` | Storage 서버 실행 | `make run-storage` |
| `make run-crawler` | 크롤러 실행 | `make run-crawler SOURCE=bca LIMIT=50` |
| `make test-crawler` | 크롤러 테스트 | `make test-crawler SOURCE=gebiz` |
| `make lint` | 코드 스타일 체크 | `make lint` |
| `make format` | 코드 자동 포맷팅 | `make format` |
