---
name: "git_ops"
description: "A skill to handle common git operations like commit, push, and status checks."
---

# Git Operations Skill

이 스킬은 프로젝트 내에서 Git 관련 작업을 표준화하고 안전하게 수행하기 위해 사용합니다.

## Capabilities

1.  **Smart Commit**: 변경된 파일만 스테이징하고, 의미 있는 커밋 메시지로 커밋합니다.
2.  **Status Check**: 현재 작업 트리 상태를 확인합니다.

## Instructions

AI 에이전트는 다음 절차에 따라 Git 작업을 수행해야 합니다.

### 1. Check Status
먼저 현재 변경 사항을 확인합니다.
```bash
git status
```

### 2. Stage & Commit
변경 사항이 확인되면, 모든 변경을 스테이징하고 커밋합니다. 커밋 메시지는 변경 내용을 명확히 설명해야 합니다.

```bash
git add .
git commit -m "[Type] Description of changes"
```
*Type convention*:
- `feat`: 새로운 기능 추가
- `fix`: 버그 수정
- `docs`: 문서 변경
- `style`: 코드 포맷팅 (로직 변경 없음)
- `refactor`: 리팩토링
- `chore`: 빌드 업무, 패키지 매니저 설정 등

### 3. Auto-Commit After File Edits (CRITICAL)

**중요한 파일(spider, pipeline, schema 등)을 수정한 후에는 반드시 즉시 커밋해야 합니다.**

이는 파일 손실이나 의도하지 않은 변경을 방지하기 위함입니다.

**자동 커밋 대상 파일:**
- `src/spiders/**/*.py` - 모든 spider 파일
- `src/items.py` - 데이터 스키마
- `src/pipelines.py` - 파이프라인
- `src/settings.py` - 설정 파일

**절차:**
```bash
# 1. 변경된 파일 확인
git status

# 2. 해당 파일만 스테이징
git add <modified_file>

# 3. 즉시 커밋 (변경 내용 설명 포함)
git commit -m "[Type] Brief description

- Detail 1
- Detail 2
- Detail 3"

# 4. 확인
git log -1 --stat
```

**커밋 타이밍:**
- `replace_file_content` 또는 `multi_replace_file_content` 실행 직후
- `write_to_file`로 중요 파일 생성 직후
- 여러 파일을 연속으로 수정하는 경우, 각 파일마다 커밋

**예시:**
```bash
git add collector/src/spiders/singapore/gebiz_spider.py
git commit -m "feat: Add category filtering to GeBIZ spider

- Add construction category keywords
- Implement filtering logic  
- Fix selector issues"
```

### 4. Verification
커밋 후 로그를 확인하여 제대로 반영되었는지 검증합니다.
```bash
git log -1 --oneline
```
