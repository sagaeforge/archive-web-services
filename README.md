# archive-web-services

**웹 서비스 · 백엔드 · 도구** 아카이브입니다.

## 구성

| 디렉터리 | 내용 | 커밋 | 기간 |
|---|---|---:|---|
| [`crawler/`](crawler) | 싱가포르 건설 프로젝트 ELT 수집 시스템 — Playwright + FastAPI + PostgreSQL | 35 | 2026.01 |
| [`knowhow-base/`](knowhow-base) | 지식 관리 서비스 — FastAPI(BE) + Next.js(FE) | 3 | 2025.04–2026.08 |
| [`calendar/calendar-be/`](calendar/calendar-be) | 캘린더 백엔드 — Kotlin / Spring Boot / Flyway / OAuth2 | 1 | 2026.08 |
| [`calendar/calendar-fe/`](calendar/calendar-fe) | 캘린더 프론트엔드 — Next.js 15 | 2 | 2025.03–2026.08 |
| [`manim/`](manim) | 컴파일러 설명 영상 (manim) | 1 | 2026.01 |
| [`portfolio-site/`](portfolio-site) | 개인 포트폴리오 정적 사이트 | 1 | 2021.12 |
| [`translator/`](translator) | Papago / Google 동시 번역 스크립트 | 1 | 2026.08 |
| [`paperbot/`](paperbot) | Next.js 습작 — 디스코드 클론 스터디 브랜치 포함 | 28 | 2024.03 |
| [`docker-samples/`](docker-samples) | Docker 실습 — Next.js / Bun / Samba / 정적 웹 | 6 | 2026.08–2023.09 |

## 자격증명

원본에 하드코딩돼 있던 값은 전부 환경변수로 바꿔 커밋했습니다.
히스토리에도 실제 값은 들어있지 않습니다.

| 프로젝트 | 필요한 환경변수 |
|---|---|
| `calendar/calendar-be` | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `DB_URL`, `DB_USER`, `DB_PASSWORD` |
| `translator` | `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET` |
| `knowhow-base` | `.env` 참고 (`knowhow-base-be/.env.example`) |

## 히스토리 보존 방식

각 프로젝트는 원본 저장소의 커밋 히스토리를 그대로 유지한 채 `git subtree` 방식으로 편입했습니다.
원본의 모든 브랜치 끝점은 `legacy/<프로젝트>/<브랜치>` 태그로 남아 있습니다.

```bash
git tag -l 'legacy/*'                      # 보존된 원본 브랜치 목록
git log  legacy/<프로젝트>/<브랜치>          # 그 프로젝트의 원본 커밋 히스토리
git show legacy/<프로젝트>/<브랜치>          # 편입 직전 최종 상태
```

> ⚠️ `git log -- <디렉터리>/` 로는 편입 커밋 1개만 보입니다.
> 서브트리 편입에 `-s ours` 병합을 써서 main 쪽 경로 히스토리에는 병합 커밋만 남기 때문입니다.
> **원본 커밋은 전부 이 저장소 안에 그대로 있고, 위의 `legacy/*` 태그로 접근합니다.**

보존된 태그 19개:

```
  legacy/calendar-fe/main
  legacy/calendar-fe/wip/archive-import
  legacy/crawler/main
  legacy/docker-nextjs-components/main
  legacy/docker-nextjs-components/wip/archive-import
  legacy/docker-simple-bun-next/main
  legacy/docker-simple-bun-next/wip/archive-import
  legacy/docker-simple-next/main
  legacy/docker-simple-next/wip/archive-import
  legacy/paperbot/feature/ReMin
  legacy/paperbot/feature/hardpaper
  legacy/paperbot/feature/hardpaper_java_server
  legacy/paperbot/main
  legacy/paperbot/study/discord-clone/ReMin
  legacy/paperbot/study/discord-clone/hardpaper
  legacy/knowhow-base/master
  legacy/knowhow-base/snapshot/2025-05-02
  legacy/knowhow-base/tag/snapshot/2025-05-02/master
  legacy/knowhow-base/wip/archive-import
```

---

*이 저장소는 아카이브입니다. 유지보수하지 않습니다.*
