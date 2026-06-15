---
name: game-run
description: Python/Pygame 슈팅 게임을 실행하고 동작을 확인하는 스킬. "게임 실행해줘", "실행해봐", "게임 돌려봐", "테스트해줘", "작동하는지 봐줘", "실행 오류 확인해줘" 등 게임 실행·검증 요청 시 반드시 이 스킬을 사용할 것.
---

# 게임 실행 스킬

이 스킬은 Pygame 슈팅 게임을 실행하고 오류 여부를 확인한다.

## 실행 절차

### 1. 전제 조건 확인

파일 존재 여부 확인:
- `main.py` — 없으면 "게임 파일이 없습니다. game-orchestrate 스킬로 먼저 게임을 만들어주세요" 안내
- `requirements.txt` — 있으면 내용 확인

### 2. 의존성 확인

```bash
pip show pygame
```

pygame이 설치되지 않은 경우:
```bash
pip install pygame
```

### 3. 문법 검사 (실행 전)

Pygame은 GUI 창을 열어야 하므로, 실행 전 Python 문법 검사를 먼저 수행한다:

```bash
python -m py_compile main.py player.py enemy.py bullet.py game.py
```

오류 발생 시: 오류 메시지를 읽고 해당 파일을 수정한다.

### 4. import 검사

```bash
python -c "import main" 2>&1
```

import 오류 발생 시: 누락된 모듈이나 잘못된 참조를 수정한다.

### 5. 결과 보고

실행 가능성을 판단하여 보고한다:

**성공 (문법·import 오류 없음):**
```
게임을 실행할 준비가 완료되었습니다.

실행 방법:
  python main.py

조작키: (game-spec.md에서 확인한 조작법)
```

**실패 (오류 발견):**
```
[오류 종류] 발견됨

파일: {파일명}
오류: {오류 메시지}
수정 내용: {수정한 내용}

수정 완료 후 다시 실행해보세요: python main.py
```

## 주의사항

- Pygame은 디스플레이 장치가 필요하여 `python main.py`를 직접 실행하면 창이 열린다. 자동화 환경에서는 문법 검사와 import 검사로 대체한다.
- Windows 환경에서 실행 시 `python main.py`를 터미널에서 직접 실행하도록 안내한다.
- 실행 중 오류(런타임 오류)는 사용자가 실행한 후 오류 메시지를 공유하면 분석한다.
