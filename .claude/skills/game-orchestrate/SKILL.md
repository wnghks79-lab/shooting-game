---
name: game-orchestrate
description: Python/Pygame 탑다운 2D 슈팅 게임 개발 워크플로우를 조율하는 오케스트레이터. "슈팅 게임 만들어줘", "게임 개발해줘", "기능 추가해줘", "새 기능 넣어줘", "보스 추가해줘", "난이도 올려줘", "다시 만들어줘", "업데이트해줘", "게임 고쳐줘" 등 게임 개발·수정·확장 요청이 있을 때 반드시 이 스킬을 사용할 것.
---

# 슈팅 게임 개발 오케스트레이터

**실행 모드:** 하이브리드 (기획·개발·QA는 에이전트 팀, 실행 검증은 서브 에이전트)

## Phase 0: 컨텍스트 확인

워크플로우 시작 전 기존 작업 상태를 파악한다.

- `_workspace/` 존재 여부 확인
- 프로젝트 루트의 Python 소스 파일 존재 여부 확인 (main.py, player.py 등)
- 사용자 요청이 신규 개발인지 기존 수정인지 판별

**분기:**
| 상태 | 실행 모드 |
|------|----------|
| 소스 파일 없음 | 초기 개발 — Phase 1부터 전체 실행 |
| 소스 파일 있고 기능 추가 요청 | 부분 실행 — game-developer + game-qa만 호출 |
| 소스 파일 있고 버그 수정 요청 | game-qa만 호출 |
| 전체 재개발 요청 | 기존 `_workspace/`를 `_workspace_prev/`로 이동 후 전체 실행 |

## Phase 1: 기획 (game-planner)

**실행 모드:** 서브 에이전트

에이전트 정의: `.claude/agents/game-planner.md`

**입력:** 사용자의 게임 요구사항
**출력:** `_workspace/game-spec.md`

game-planner를 서브 에이전트로 호출하여 게임 사양을 작성한다. 호출 시 사용자 요청 전문을 그대로 전달한다.

## Phase 2: 구현 (game-developer)

**실행 모드:** 서브 에이전트

에이전트 정의: `.claude/agents/game-developer.md`

**입력:** `_workspace/game-spec.md`
**출력:** 프로젝트 루트의 Python 소스 파일들

game-developer를 서브 에이전트로 호출한다. `_workspace/game-spec.md`를 읽고 코드를 구현하도록 지시한다. 기존 파일이 있으면 수정 모드로 진행한다고 명시한다.

## Phase 3: QA (game-qa)

**실행 모드:** 서브 에이전트

에이전트 정의: `.claude/agents/game-qa.md`

**입력:** 구현된 소스 파일들, `_workspace/game-spec.md`
**출력:** `_workspace/qa-report.md`

game-qa를 서브 에이전트로 호출한다. 구현된 파일들과 게임 사양을 비교 검증하도록 지시한다.

QA 결과에 치명적 버그가 있으면 game-developer를 재호출하여 수정한다 (최대 2회 반복).

## Phase 4: 결과 보고

사용자에게 다음을 요약 보고한다:

1. **구현된 기능 목록** — game-spec.md의 기능 중 완료된 것
2. **파일 구조** — 생성/수정된 파일 목록
3. **실행 방법**:
   ```bash
   pip install pygame
   python main.py
   ```
4. **알려진 제한사항** — QA 보고서에서 미해결 항목

## 에러 핸들링

- game-planner 실패: 기본 갤러가 스타일 사양으로 진행
- game-developer 실패: 오류 메시지를 사용자에게 보고하고 중단
- game-qa 치명적 버그 2회 미해결: 버그 내용을 사용자에게 보고하고 수동 확인 요청

## 테스트 시나리오

**정상 흐름:**
1. "탑다운 슈팅 게임 만들어줘" → game-planner 사양 작성 → game-developer 구현 → game-qa 검증 → 결과 보고

**후속 작업 흐름:**
1. "보스 몬스터 추가해줘" → 기존 코드 확인 → game-developer 기능 추가 → game-qa 검증 → 결과 보고

**에러 흐름:**
1. game-qa가 import 오류 발견 → game-developer 재호출로 수정 → 재검증
