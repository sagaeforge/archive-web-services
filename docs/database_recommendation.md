# Database Strategy Recommendation

현재 프로젝트의 요구사항(경제성 분석을 위한 정형 데이터 + 기술/분야별 확장을 위한 유연성)을 고려했을 때, **PostgreSQL**이 가장 적합한 엔진이며, 이를 제공하는 클라우드 서비스로 **Supabase** 또는 **AWS RDS**를 추천합니다.

## 1. Core Recommendation: PostgreSQL

왜 PostgreSQL인가?

1.  **Hybrid Model (Relational + JSON)**:
    - **경제/기본 정보 (Structured)**: 프로젝트 ID, 발주처, 금액, 날짜 등은 RDS처럼 엄격한 스키마(`Table`)로 관리하여 정합성을 보장합니다.
    - **기술/분야 정보 (Semi-Structured)**: 시방서의 기술적 스펙, 지반 데이터 등 구조가 일정하지 않은 데이터는 **`JSONB`** 타입에 저장하여 NoSQL(MongoDB)처럼 유연하게 확장할 수 있습니다.
2.  **Future-Proof (AI Ready)**:
    - 추후 수집된 텍스트(시방서 요약 등)를 벡터화하여 유사 프로젝트 검색(RAG)을 구현할 때, **`pgvector`** 확장만 설치하면 별도의 Vector DB 없이 바로 AI 기능을 붙일 수 있습니다.

## 2. Service Options

### Option A: Supabase (Developer Friendly) - **Strongly Recommended for Early Stage**
- **특징**: "Firebase alternative"를 표방하지만 내부는 표준 PostgreSQL입니다.
- **장점**:
    - **Free Tier**: 초기에 비용 없이 시작 가능.
    - **Dashboard**: 훌륭한 웹 UI로 데이터를 엑셀처럼 보거나 관리하기 편함.
    - **API**: DB를 생성하면 자동으로 REST/GraphQL API도 제공해줌 (우리가 만든 FastAPI와 별개로 백오피스용으로 유용).
- **적합성**: 빠른 개발과 시각적인 데이터 관리가 필요한 현재 단계에 최적.

### Option B: AWS RDS / Aurora (Enterprise Standard)
- **특징**: 가장 표준적이고 안정적인 관리형 서비스.
- **장점**:
    - **Scalability**: 엔터프라이즈급 확장성.
    - **Ecosystem**: 다른 AWS 서비스(Lambda, ECS 등)와 연동이 강력함.
- **적합성**: 서비스가 커져서 트래픽이 폭증하거나, 회사 규정상 AWS를 써야 할 때.

## 3. Migration Strategy

현재 코드(`Storage`)는 이미 `SQLAlchemy`를 사용하고 있어, DB 엔진 변경이 매우 쉽습니다.

```python
# storage/src/database.py

# 현재 (SQLite)
# SQLALCHEMY_DATABASE_URL = "sqlite:///./construction_data.db"

# 변경 후 (PostgreSQL)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:pass@host/db")
```

**제안하는 로드맵:**
1.  현재 로컬 개발은 **SQLite**로 빠르게 기능 구현.
2.  데이터가 쌓이기 시작하거나 협업이 필요하면 **Supabase** 무료 티어 생성.
3.  `.env` 파일에 `DATABASE_URL`만 교체하면 즉시 마이그레이션 완료.
4.  추후 AI 검색 도입 시 `pgvector` 활성화.
