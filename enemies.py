import pygame
import math
import random
from settings import *
from bullets import EnemyBullet


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, stage):
        super().__init__()
        self.stage       = stage
        self.hp          = ENEMY_HP[stage]
        self.score_value = ENEMY_SCORE[stage]
        self._shoot_ms   = ENEMY_SHOOT_MS[stage]
        self._last_shot  = pygame.time.get_ticks() + random.randint(500, 2000)
        self.image       = self._make_image()
        self.rect        = self.image.get_rect(centerx=x, centery=y)

    def _make_image(self):
        w, h = 26, 22
        body    = [(200, 50, 50), (180, 80, 20), (140, 30, 160), (120, 20, 20)]
        accent  = [ORANGE,        YELLOW,         PINK,           RED          ]
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(surf, body[self.stage],   (1,      3,      w - 2, h - 6), border_radius=3)
        pygame.draw.rect(surf, accent[self.stage], (w//2-5, 3,      10,    7),     border_radius=2)
        pygame.draw.circle(surf, WHITE, (7,     h - 6), 3)
        pygame.draw.circle(surf, WHITE, (w - 7, h - 6), 3)
        pygame.draw.circle(surf, BLACK, (7,     h - 6), 1)
        pygame.draw.circle(surf, BLACK, (w - 7, h - 6), 1)
        return surf

    def take_hit(self, dmg=1):
        self.hp -= dmg
        return self.hp <= 0

    def try_shoot(self, player_rect):
        now = pygame.time.get_ticks()
        if now - self._last_shot >= self._shoot_ms:
            self._last_shot = now
            return EnemyBullet(self.rect.centerx, self.rect.bottom)
        return None


# ─────────────────────────────────────────────────────────────────────────────


class Lieutenant(pygame.sprite.Sprite):
    def __init__(self, x, stage):
        super().__init__()
        self.stage       = stage
        self.hp          = LT_HP[stage]
        self.score_value = LT_SCORE[stage]
        self._speed      = LT_SPEED[stage]
        self._shoot_ms   = LT_SHOOT_MS[stage]
        self._last_shot  = pygame.time.get_ticks() + random.randint(300, 1200)
        self.image       = self._make_image()
        self.rect        = self.image.get_rect(centerx=x, top=-40)
        self._target_y   = random.randint(80, 220)
        self._angle      = random.uniform(0, math.pi * 2)
        self._entering   = True

    def _make_image(self):
        w, h   = 34, 28
        colors = [ORANGE, (220, 130, 0), (200, 80, 180), (180, 40, 40)]
        surf   = pygame.Surface((w, h), pygame.SRCALPHA)
        c      = colors[self.stage]
        pts    = [(w//2, 0), (w-2, h//2-4), (w-2, h//2+4),
                  (w//2, h), (2,   h//2+4), (2,   h//2-4)]
        pygame.draw.polygon(surf, c,     pts)
        pygame.draw.polygon(surf, WHITE, pts, 1)
        pygame.draw.circle(surf, WHITE,  (w // 2, h // 2), 5)
        pygame.draw.circle(surf, YELLOW, (w // 2, h // 2), 3)
        return surf

    def update(self):
        if self._entering:
            self.rect.y += self._speed * 2
            if self.rect.top >= self._target_y:
                self.rect.top  = self._target_y
                self._entering = False
        else:
            self._angle += 0.025
            self.rect.x += math.sin(self._angle) * self._speed * 1.2
            self.rect.y += math.sin(self._angle * 0.5) * 0.8
            self.rect.clamp_ip(pygame.Rect(10, 60, SCREEN_WIDTH - 20, 260))

    def take_hit(self, dmg=1):
        self.hp -= dmg
        return self.hp <= 0

    def try_shoot(self, player_rect):
        now = pygame.time.get_ticks()
        if now - self._last_shot >= self._shoot_ms:
            self._last_shot = now
            dx   = player_rect.centerx - self.rect.centerx
            dy   = player_rect.centery - self.rect.centery
            dist = max(1, math.hypot(dx, dy))
            sp   = ENEMY_BULLET_SPEED + self.stage * 0.5
            return EnemyBullet(self.rect.centerx, self.rect.bottom,
                               dx=dx / dist * sp, dy=dy / dist * sp)
        return None

    def drop_items(self):
        count = random.choice([1, 2])
        return [(self.rect.centerx + random.randint(-20, 20),
                 self.rect.centery + random.randint(-10, 10))
                for _ in range(count)]


# ─────────────────────────────────────────────────────────────────────────────


class Boss(pygame.sprite.Sprite):
    def __init__(self, stage):
        super().__init__()
        self.stage       = stage
        self.max_hp      = BOSS_HP[stage]
        self.hp          = self.max_hp
        self._speed      = BOSS_SPEED[stage]
        self._shoot_ms   = BOSS_SHOOT_MS[stage]
        self.score_value = BOSS_SCORE[stage]
        self._last_shot  = pygame.time.get_ticks() + 1200
        self._angle      = 0.0
        self._entered    = False
        self._target_y   = 90
        self._phase2     = False
        self.image       = self._make_image()
        self.rect        = self.image.get_rect(centerx=SCREEN_WIDTH // 2, bottom=0)

    def _make_image(self):
        w, h = BOSS_W[self.stage], BOSS_H[self.stage]
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        if self.stage == 0:   # Red battleship
            pts = [(w//2,0),(w-5,h//3),(w-5,h*2//3),(w//2,h),(5,h*2//3),(5,h//3)]
            pygame.draw.polygon(surf, (180, 30, 30), pts)
            pygame.draw.polygon(surf, RED, pts, 2)
            pygame.draw.rect(surf, RED, (0,    h//3, 15,   h//3))
            pygame.draw.rect(surf, RED, (w-15, h//3, 15,   h//3))
            pygame.draw.circle(surf, ORANGE, (w // 2, h // 2), 12)
            pygame.draw.circle(surf, WHITE,  (w // 2, h // 2), 5)

        elif self.stage == 1:  # Blue cruiser
            pygame.draw.ellipse(surf, (30, 50, 180), (5,  5,  w-10, h-10))
            pygame.draw.ellipse(surf, BLUE,           (10, 10, w-20, h-20))
            pygame.draw.circle(surf, CYAN, (w // 2, h // 2), h // 4)
            for xp in (w // 4, w * 3 // 4):
                pygame.draw.rect(surf, CYAN, (xp - 5, h - 12, 10, 12))

        elif self.stage == 2:  # Purple diamond
            pts   = [(w//2,0),(w,h//2),(w//2,h),(0,h//2)]
            inner = [(w//2,h//5),(w*4//5,h//2),(w//2,h*4//5),(w//5,h//2)]
            pygame.draw.polygon(surf, (120, 30, 160), pts)
            pygame.draw.polygon(surf, PURPLE, inner)
            pygame.draw.circle(surf, PINK, (w // 2, h // 2), 10)
            # Top/bottom spikes
            pygame.draw.polygon(surf, PINK, [(w//2-5, 0), (w//2+5, 0), (w//2, -15)])
            pygame.draw.polygon(surf, PINK, [(w//2-5, h), (w//2+5, h), (w//2, h+15)])

        else:                  # Gold fortress
            pygame.draw.rect(surf, (160, 140, 0), (5, 5, w-10, h-10), border_radius=8)
            for i in range(4):
                pygame.draw.rect(surf, GOLD, (10 + i * 12, 5, 8, h - 10))
            pygame.draw.rect(surf, (160, 140, 0), (5, h//2-8, w-10, 16))
            pygame.draw.rect(surf, YELLOW, (w//2-7, 0, 14, h//3))
            pygame.draw.circle(surf, WHITE, (w // 2, h // 2), 15)
            pygame.draw.circle(surf, GOLD,  (w // 2, h // 2), 8)

        return surf

    def update(self):
        if not self._entered:
            self.rect.y += 2
            if self.rect.top >= self._target_y:
                self.rect.top  = self._target_y
                self._entered  = True
            return

        if not self._phase2 and self.hp <= self.max_hp * 0.5:
            self._phase2    = True
            self._shoot_ms  = max(300, self._shoot_ms - 200)

        self._angle += 0.012 + self.stage * 0.005
        cx   = SCREEN_WIDTH // 2
        half = cx - BOSS_W[self.stage] // 2 - 10

        if self.stage == 0:
            self.rect.centerx = int(cx + math.sin(self._angle) * half)

        elif self.stage == 1:
            m = 1.5 if self._phase2 else 1.0
            self.rect.centerx = int(cx + math.sin(self._angle) * 200 * m)
            self.rect.centery = int(self._target_y + BOSS_H[1] // 2
                                    + math.sin(self._angle * 2) * 55)

        elif self.stage == 2:
            m = 2 if self._phase2 else 1
            self.rect.centerx = int(cx + math.sin(self._angle * m) * 260)
            self.rect.centery = int(self._target_y + BOSS_H[2] // 2
                                    + math.cos(self._angle) * 70)

        else:
            m = 1.5 if self._phase2 else 1.0
            self.rect.centerx = int(cx + math.sin(self._angle * m) * 280)
            self.rect.centery = int(self._target_y + BOSS_H[3] // 2
                                    + math.sin(self._angle * 2 * m) * 75)

        self.rect.left   = max(5, self.rect.left)
        self.rect.right  = min(SCREEN_WIDTH - 5, self.rect.right)
        self.rect.top    = max(10, self.rect.top)
        self.rect.bottom = min(SCREEN_HEIGHT // 2, self.rect.bottom)

    def try_shoot(self, player_rect):
        now = pygame.time.get_ticks()
        if now - self._last_shot < self._shoot_ms:
            return []
        self._last_shot = now

        bullets = []
        bx, by  = self.rect.centerx, self.rect.bottom

        def aimed(sp=None):
            dx = player_rect.centerx - bx
            dy = player_rect.centery - by
            d  = max(1, math.hypot(dx, dy))
            s  = sp or (ENEMY_BULLET_SPEED + self.stage)
            return EnemyBullet(bx, by, dx=dx / d * s, dy=dy / d * s)

        def spread(angles, sp=None):
            s = sp or (ENEMY_BULLET_SPEED + 1)
            for a in angles:
                rad = math.radians(a)
                bullets.append(EnemyBullet(bx, by,
                                           dx=math.cos(rad) * s,
                                           dy=math.sin(rad) * s))

        if self.stage == 0:
            bullets.append(aimed())

        elif self.stage == 1:
            spread([70, 90, 110])
            if self._phase2:
                spread([50, 130])

        elif self.stage == 2:
            spread([50, 70, 90, 110, 130])
            if self._phase2:
                bullets.append(aimed(ENEMY_BULLET_SPEED + 3))

        else:   # Stage 4
            spread([50, 70, 90, 110, 130])
            bullets.append(aimed(ENEMY_BULLET_SPEED + 3))
            if self._phase2:
                sp = ENEMY_BULLET_SPEED + 2
                bullets.append(EnemyBullet(self.rect.left,  self.rect.centery, dx=-sp,      dy=sp * 0.5))
                bullets.append(EnemyBullet(self.rect.right, self.rect.centery, dx=sp,       dy=sp * 0.5))

        return bullets

    def take_hit(self, dmg=1):
        self.hp -= dmg
        return self.hp <= 0

    def draw_hp_bar(self, screen):
        bw, bh = 300, 18
        x = (SCREEN_WIDTH - bw) // 2
        y = 10
        pygame.draw.rect(screen, (30, 30, 40), (x-2, y-2, bw+4, bh+4), border_radius=4)
        ratio = max(0.0, self.hp / self.max_hp)
        fc = GREEN if ratio > 0.6 else (YELLOW if ratio > 0.3 else RED)
        pygame.draw.rect(screen, fc,    (x, y, int(bw * ratio), bh), border_radius=3)
        pygame.draw.rect(screen, WHITE, (x, y, bw, bh), 2, border_radius=3)
        font  = pygame.font.SysFont(None, 22)
        label = font.render(f"BOSS  {self.hp} / {self.max_hp}", True, WHITE)
        screen.blit(label, (x + bw // 2 - label.get_width() // 2, y + 1))
