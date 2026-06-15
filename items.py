import pygame
import math
from settings import *


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        self._draw_star(self.image)
        self.rect = self.image.get_rect(centerx=x, centery=y)
        self.dy = ITEM_SPEED
        self._born = pygame.time.get_ticks()

    def _draw_star(self, surf):
        cx, cy = 12, 12
        pts = []
        for i in range(10):
            a = math.pi * i / 5 - math.pi / 2
            r = 11 if i % 2 == 0 else 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        pygame.draw.polygon(surf, YELLOW, pts)
        pygame.draw.polygon(surf, GOLD,   pts, 1)
        pygame.draw.circle(surf, WHITE, (cx, cy), 3)

    def update(self):
        self.rect.y += self.dy
        if self.rect.top > SCREEN_HEIGHT or pygame.time.get_ticks() - self._born > ITEM_LIFETIME_MS:
            self.kill()


class BombItem(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((22, 22), pygame.SRCALPHA)
        self._draw_bomb(self.image)
        self.rect = self.image.get_rect(centerx=x, centery=y)
        self.dy = ITEM_SPEED
        self._born = pygame.time.get_ticks()

    def _draw_bomb(self, surf):
        pygame.draw.circle(surf, BLUE,       (11, 13), 9)
        pygame.draw.circle(surf, LIGHT_BLUE, (8,  10), 4)
        pygame.draw.circle(surf, CYAN,       (8,  10), 2)
        pygame.draw.line(surf, GRAY, (11, 4), (15, 0), 2)
        pygame.draw.circle(surf, YELLOW, (15, 0), 2)

    def update(self):
        self.rect.y += self.dy
        if self.rect.top > SCREEN_HEIGHT or pygame.time.get_ticks() - self._born > ITEM_LIFETIME_MS:
            self.kill()
