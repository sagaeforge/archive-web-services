# Database Setup Guide

시스템은 기본적으로 **SQLite**로 동작하도록 설정되어 있으나, 운영 환경에서는 **PostgreSQL**을 권장합니다.

## 1. Quick Start (SQLite)
별도의 설치 없이 바로 실행 가능합니다. `storage/.env` 파일이 기본적으로 SQLite를 가리키고 있습니다.

```bash
# storage/.env
DATABASE_URL=sqlite:///./construction_data.db
```

## 2. PostgreSQL Setup (Recommended)

### A. Using Supabase (Cloud)
1. [Supabase](https://supabase.com) 프로젝트 생성
2. Project Settings -> Database -> Connection String 복사
3. `.env` 파일 수정:
   ```bash
   DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
   ```

### B. Using Docker Compose (For DB Only)
1. Docker 폴더로 이동하여 실행:
   ```bash
   cd docker
   docker-compose up -d
   ```
2. **PostgreSQL 데이터베이스**만 실행됩니다.
3. Storage API는 로컬 터미널에서 `make run-storage` 로 실행하세요. (디버깅에 더 유리함)
3. Storage API는 `http://localhost:8000`에서 접근 가능합니다.

## 3. Migration
서비스가 실행될 때(`src/main.py`), `SQLAlchemy`가 자동으로 테이블을 생성합니다. (Auto-migration)
