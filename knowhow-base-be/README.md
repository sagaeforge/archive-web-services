# Knowhow Base API

FastAPI 기반의 백엔드 API 서버입니다.

## 개발 환경 설정

### 1. 직접 실행

1. Python 3.11 이상 설치
2. 가상환경 생성 및 활성화
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   .\venv\Scripts\activate  # Windows
   ```
3. 의존성 설치
   ```bash
   pip install -r requirements.txt
   ```
4. 환경 변수 설정

   - `.env` 파일을 생성하고 다음 변수들을 설정합니다:

   ```
   APP_NAME=Knowhow Base API
   DEBUG=True
   SECRET_KEY=your_secret_key_here
   PORT=8080

   # PostgreSQL 설정
   POSTGRES_SERVER=localhost
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=password
   POSTGRES_DB=fastapi_db
   POSTGRES_PORT=5432

   # CORS 설정 (개발 환경)
   CORS_ORIGINS=["*"]
   ```

### 2. Docker를 사용한 개발 환경

1. 개발용 Docker Compose 실행

   ```bash
   # 실행 권한 부여
   chmod +x docker/start-dev.sh

   # 개발 환경 시작
   ./docker/start-dev.sh
   ```

2. 개발 환경이 시작되면 다음 서비스가 실행됩니다:

   - PostgreSQL: localhost:5432
   - 마크다운 저장소: Docker 컨테이너 'markdown_storage'

3. 로컬 애플리케이션과 Docker 컨테이너 연결

   애플리케이션 실행 시 다음 환경 변수를 설정하세요:

   ```
   STORAGE_TYPE=docker
   DOCKER_CONTAINER_NAME=markdown_storage
   DOCKER_CONTAINER_PATH=/data
   DOCKER_LOCAL_TEMP_PATH=/tmp/docker_storage
   ```

4. 개발 환경 중지

   ```bash
   # 실행 권한 부여
   chmod +x docker/stop-dev.sh

   # 개발 환경 중지
   ./docker/stop-dev.sh
   ```

## 실행 방법

1. 개발 서버 실행

   ```bash
   python -m app.main
   ```

   또는

   ```bash
   uvicorn app.main:app --reload
   ```

2. API 문서 확인
   - Swagger UI: http://localhost:8080/docs
   - OpenAPI 스키마: http://localhost:8080/openapi.json

## Docker Compose를 사용한 전체 서비스 실행

모든 서비스(데이터베이스, 마크다운 저장소, API 서버)를 한 번에 실행:

```bash
# 실행 권한 부여
chmod +x docker/start.sh

# 서비스 시작
./docker/start.sh
```

## 테스트 실행

```bash
pytest
```

## 코드 포맷팅

```bash
# 코드 포맷팅
black .

# import 정렬
isort .
```

## 데이터베이스 마이그레이션

1. 마이그레이션 생성

   ```bash
   alembic revision --autogenerate -m "description"
   ```

2. 마이그레이션 적용
   ```bash
   alembic upgrade head
   ```

## 배포 환경 설정

1. `.env` 파일에서 다음 설정을 변경합니다:

   - `DEBUG=False`
   - `SECRET_KEY`를 강력한 랜덤 문자열로 변경
   - `CORS_ORIGINS`를 실제 도메인으로 변경
   - 데이터베이스 접속 정보를 실제 환경에 맞게 변경

2. 데이터베이스 연결 풀 설정을 환경에 맞게 조정:
   - `DB_POOL_SIZE`
   - `DB_MAX_OVERFLOW`
   - `DB_POOL_TIMEOUT`
   - `DB_POOL_RECYCLE`

## 보안 고려사항

1. `.env` 파일은 절대 버전 관리에 포함되지 않도록 `.gitignore`에 추가되어 있습니다.
2. 운영 환경에서는 `SECRET_KEY`를 안전하게 관리해야 합니다.
3. CORS 설정은 운영 환경에서 구체적인 도메인만 허용하도록 설정해야 합니다.
4. 데이터베이스 접속 정보는 안전하게 관리해야 합니다.
