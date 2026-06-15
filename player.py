import math
import pygame
from settings import *
from bullets import PlayerBullet


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self._bullet_count = 3
        self.image = self._make_image()
        self.rect  = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom  = SCREEN_HEIGHT - 20

        self._shoot_delay = PLAYER_SHOOT_MS
        self._last_shot   = 0
        self._invincible  = False
        self._inv_end     = 0
        self._blink       = 0

    def _make_image(self):
        W, H = PLAYER_W, PLAYER_H
        cx   = W // 2
        powered = self._bullet_count > 3

        surf = pygame.Surface((W, H), pygame.SRCALPHA)

        # 색상: 기본=군용 회청색, 파워업=시안
        if not powered:
            c_body   = (160, 200, 235)
            c_wing   = (110, 150, 190)
            c_dark   = (70,  110, 155)
            c_canopy = (60,  150, 255)
        else:
            c_body   = (80,  235, 255)
            c_wing   = (40,  190, 235)
            c_dark   = (20,  130, 175)
            c_canopy = (200, 255, 255)

        # 주날개 (델타익): 기체 앞쪽~후방으로 크게 펼쳐지는 삼각형
        wing_pts = [
            (cx,      H * 2 // 7),    # 날개 앞쪽 기체 연결점
            (0,       H * 5 // 7),    # 왼쪽 날개 끝
            (cx - 3,  H - 3),         # 왼쪽 꼬리
            (cx + 3,  H - 3),         # 오른쪽 꼬리
            (W,       H * 5 // 7),    # 오른쪽 날개 끝
        ]
        pygame.draw.polygon(surf, c_wing, wing_pts)
        pygame.draw.polygon(surf, c_dark, wing_pts, 1)

        # 꼬리 수평 안정판: 날개 끝~꼬리 사이 소형 삼각형
        stab_l = [(cx - 4, H * 11 // 14), (3,     H - 5), (cx - 2, H - 3)]
        stab_r = [(cx + 4, H * 11 // 14), (W - 3, H - 5), (cx + 2, H - 3)]
        pygame.draw.polygon(surf, c_dark, stab_l)
        pygame.draw.polygon(surf, c_dark, stab_r)

        # 동체(기체): 가늘고 긴 폴리곤, 기수가 맨 위
        body_pts = [
            (cx,     0),              # 기수
            (cx - 4, H // 7),         # 캐노피 좌측
            (cx - 5, H * 2 // 5),     # 흡기구 좌측
            (cx - 5, H * 3 // 4),     # 동체 후방 좌측
            (cx - 3, H - 1),          # 꼬리 좌측
            (cx + 3, H - 1),          # 꼬리 우측
            (cx + 5, H * 3 // 4),
            (cx + 5, H * 2 // 5),
            (cx + 4, H // 7),
        ]
        pygame.draw.polygon(surf, c_body, body_pts)
        pygame.draw.polygon(surf, c_dark, body_pts, 1)

        # 조종석 캐노피
        pygame.draw.ellipse(surf, c_canopy, (cx - 4, 2, 8, 15))
        # 캐노피 반사광
        pygame.draw.ellipse(surf, (220, 240, 255), (cx - 2, 3, 3, 6))

        # 엔진 노즐
        pygame.draw.ellipse(surf, ORANGE, (cx - 3, H - 6, 6, 6))
        pygame.draw.ellipse(surf, YELLOW, (cx - 2, H - 5, 4, 4))

        return surf

    def update(self):
        if self._invincible:
            now = pygame.time.get_ticks()
            if now > self._inv_end:
                self._invincible = False
                self.image.set_alpha(255)
            else:
                self._blink += 1
                self.image.set_alpha(60 if (self._blink // 4) % 2 == 0 else 255)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.rect.x += PLAYER_SPEED
        if keys[pygame.K_UP]    or keys[pygame.K_w]: self.rect.y -= PLAYER_SPEED
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: self.rect.y += PLAYER_SPEED
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

    def shoot(self, player_bullets):
        now = pygame.time.get_ticks()
        if now - self._last_shot < self._shoot_delay:
            return
        self._last_shot = now

        n = self._bullet_count
        if n <= 3:
            # 기본 3발: 좁게 퍼지며 위로 직선 발사
            for ox in (-7, 0, 7):
                player_bullets.add(PlayerBullet(self.rect.centerx + ox, self.rect.top))
        else:
            # 파워업: n발을 -45° ~ +45° 균등 분배
            for i in range(n):
                angle_deg = -45 + i * (90 / (n - 1))
                rad = math.radians(angle_deg)
                dx  = math.sin(rad) * PLAYER_BULLET_SPEED
                dy  = -math.cos(rad) * PLAYER_BULLET_SPEED
                player_bullets.add(
                    PlayerBullet(self.rect.centerx, self.rect.top, dx=dx, dy=dy)
                )

    def activate_powerup(self):
        self._bullet_count += 3
        self.image = self._make_image()

    def reset_power(self):
        self._bullet_count = 3
        self.image = self._make_image()

    def activate_invincible(self):
        self._invincible = True
        self._inv_end    = pygame.time.get_ticks() + PLAYER_INVINCIBLE_MS
        self._blink      = 0

    @property
    def can_be_hit(self):
        return not self._invincible
