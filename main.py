import pygame
import sys
from settings import FPS, SCREEN_WIDTH, SCREEN_HEIGHT, TITLE
from game import Game


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    Game(screen, clock).run()
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
