import pygame
from settings import *


class PlayerBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx=0, dy=None):
        super().__init__()
        self.image = pygame.Surface((PLAYER_BULLET_W, PLAYER_BULLET_H), pygame.SRCALPHA)
        pygame.draw.rect(self.image, CYAN,  (0, 0, PLAYER_BULLET_W, PLAYER_BULLET_H), border_radius=2)
        pygame.draw.rect(self.image, WHITE, (1, 0, PLAYER_BULLET_W - 2, 4))
        self.rect = self.image.get_rect(centerx=x, bottom=y)
        self.dx = dx
        self.dy = -PLAYER_BULLET_SPEED if dy is None else dy

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if (self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT
                or self.rect.right < 0 or self.rect.left > SCREEN_WIDTH):
            self.kill()


class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, dx=0, dy=None):
        super().__init__()
        w, h = ENEMY_BULLET_W, ENEMY_BULLET_H
        self.image = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, RED,    (0, 0, w, h))
        pygame.draw.ellipse(self.image, ORANGE, (1, 1, w - 2, h // 2))
        self.rect = self.image.get_rect(centerx=x, top=y)
        self.dx = dx
        self.dy = ENEMY_BULLET_SPEED if dy is None else dy

    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
        if (self.rect.top > SCREEN_HEIGHT or self.rect.right < 0
                or self.rect.left > SCREEN_WIDTH or self.rect.bottom < 0):
            self.kill()
