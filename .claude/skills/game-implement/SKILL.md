---
name: game-implement
description: Python/Pygame 슈팅 게임의 특정 기능을 구현하거나 수정하는 스킬. "플레이어 이동 구현", "총알 발사 추가", "적 AI 넣어줘", "파워업 추가", "점수판 만들어줘", "사운드 추가", "배경 추가", "게임 오버 화면" 등 특정 게임 기능 단위의 구현·수정 요청에 사용. game-orchestrate로 전체 개발 흐름을 다루기보다 단일 기능을 빠르게 구현할 때 적합.
---

# 게임 기능 구현 스킬

이 스킬은 슈팅 게임의 특정 기능 하나를 빠르게 구현하거나 수정할 때 사용한다.

## 실행 절차

### 1. 현재 코드 파악
- 프로젝트 루트의 Python 파일들을 읽는다
- 관련 파일의 기존 클래스/함수 구조를 파악한다
- settings.py의 상수를 확인한다

### 2. 구현할 기능 분석
요청된 기능을 다음 기준으로 분류한다:

| 기능 유형 | 수정 대상 파일 |
|----------|--------------|
| 플레이어 동작 (이동, 발사, 무적) | player.py, settings.py |
| 적 동작 (이동 패턴, 공격, 스폰) | enemy.py, settings.py |
| 총알/발사체 | bullet.py |
| 게임 상태 (점수, 레벨, 목숨) | game.py, main.py |
| UI (점수판, 게임오버, 시작화면) | main.py, game.py |
| 사운드 | main.py 또는 전용 sound.py |
| 파워업 아이템 | powerup.py (신규 생성) |

### 3. 구현 원칙

**Pygame 스프라이트 패턴 (클래스 구현 시):**
```python
class NewFeature(pygame.sprite.Sprite):
    def __init__(self, *args):
        super().__init__()
        self.image = pygame.Surface((WIDTH, HEIGHT))
        self.rect = self.image.get_rect()
    
    def update(self):
        # 매 프레임 호출되는 업데이트 로직
        pass
```

**settings.py 상수 추가 (새 기능의 파라미터):**
```python
# 새 기능의 설정값은 반드시 settings.py에 상수로 정의
NEW_FEATURE_SPEED = 5
NEW_FEATURE_DAMAGE = 10
```

**기존 코드 수정 시:**
- 파일을 읽기 → 수정 위치 파악 → Edit 도구로 최소 변경
- 기존 로직을 완전히 교체하지 않고 확장

### 4. 통합 확인
- main.py에서 새 클래스/기능이 import되는지 확인
- 스프라이트 그룹에 추가되는지 확인
- 게임 루프에서 update()와 draw()가 호출되는지 확인

### 5. 구현 후 보고
구현한 내용을 간략히 요약한다:
- 수정된 파일과 변경 내용
- 실행 방법 (`python main.py`)
- 추가로 필요한 작업 (있다면)

## 공통 Pygame 패턴 참조

**충돌 감지:**
```python
# 총알-적 충돌
hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
# 적-플레이어 충돌
hits = pygame.sprite.spritecollide(player, enemies, True)
```

**화면 경계 처리:**
```python
# 화면 밖으로 나가면 삭제
if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
    self.kill()
```

**텍스트 렌더링:**
```python
font = pygame.font.SysFont(None, 36)
text = font.render(f"Score: {score}", True, WHITE)
screen.blit(text, (10, 10))
```
