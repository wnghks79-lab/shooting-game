import pygame
import random
import math
from settings import *
from player import Player
from enemies import Enemy, Lieutenant, Boss
from items import PowerUp, BombItem


class Game:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock  = clock
        self.state  = 'menu'   # menu | playing | game_over | victory
        self.phase  = None     # wave | lieutenant | boss_warning | boss | stage_clear | respawning

        self._f_large  = pygame.font.SysFont(None, 72)
        self._f_medium = pygame.font.SysFont(None, 48)
        self._f_small  = pygame.font.SysFont(None, 32)
        self._f_tiny   = pygame.font.SysFont(None, 24)

        # Scrolling starfield
        self._stars = [(random.randint(0, SCREEN_WIDTH),
                        random.randint(0, SCREEN_HEIGHT),
                        random.randint(1, 3)) for _ in range(120)]

        self.score      = 0
        self.high_score = 0
        self.stage      = 0
        self.lives      = PLAYER_LIVES
        self.bombs      = PLAYER_BOMBS

        # Sprite groups
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets  = pygame.sprite.Group()
        self.enemies_grp    = pygame.sprite.Group()
        self.lt_grp         = pygame.sprite.Group()
        self.boss_grp       = pygame.sprite.GroupSingle()
        self.items_grp      = pygame.sprite.Group()

        self.player = None
        self.boss   = None

        # Stage / wave tracking
        self._wave_num           = 0
        self._total_waves        = 0
        self._initial_wave_count = 1
        self._next_wave_time     = None

        # Lieutenant tracking
        self._lt_spawned    = 0
        self._lt_spawn_time = 0

        # Formation direction
        self._form_dir = 1

        # Phase timing
        self._phase_time        = 0
        self._respawn_time      = 0
        self._pre_respawn_phase = None

        # Bomb flash
        self._bomb_flash       = 0
        self._bomb_flash_start = 0

    # ───────────────────────── game control ──────────────────────────────────

    def start_game(self):
        self.score = 0
        self.stage = 0
        self.lives = PLAYER_LIVES
        self.bombs = PLAYER_BOMBS
        self.player = Player()
        self.state  = 'playing'
        self._start_stage()

    def _start_stage(self):
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.enemies_grp.empty()
        self.lt_grp.empty()
        self.boss_grp.empty()
        self.items_grp.empty()
        self.boss = None

        self._wave_num        = 0
        self._total_waves     = STAGE_ENEMY_WAVES[self.stage]
        self._form_dir        = 1
        self._lt_spawned      = 0
        self._lt_spawn_time   = 0
        self._next_wave_time  = None

        self.player.rect.centerx = SCREEN_WIDTH // 2
        self.player.rect.bottom  = SCREEN_HEIGHT - 20

        self.phase = 'wave'
        self._spawn_wave()

    def _spawn_wave(self):
        self._wave_num += 1
        n    = STAGE_ENEMIES_PER_WAVE[self.stage]
        cols = min(n, 8)
        rows = math.ceil(n / cols)
        sx   = SCREEN_WIDTH // (cols + 1)
        for r in range(rows):
            for c in range(cols):
                if r * cols + c >= n:
                    break
                e = Enemy(sx * (c + 1), 55 + r * 40, self.stage)
                self.enemies_grp.add(e)
        self._initial_wave_count = max(1, len(self.enemies_grp))
        self._form_dir = 1

    def _start_lieutenant_phase(self):
        self.phase          = 'lieutenant'
        self._lt_spawned    = 0
        self._lt_spawn_time = pygame.time.get_ticks()

    def _spawn_lieutenant(self):
        x = random.randint(60, SCREEN_WIDTH - 60)
        self.lt_grp.add(Lieutenant(x, self.stage))
        self._lt_spawned    += 1
        self._lt_spawn_time  = pygame.time.get_ticks()

    def _start_boss_warning(self):
        self.phase       = 'boss_warning'
        self._phase_time = pygame.time.get_ticks()
        self.enemy_bullets.empty()

    def _spawn_boss(self):
        self.phase = 'boss'
        self.boss  = Boss(self.stage)
        self.boss_grp.add(self.boss)

    def _stage_clear(self):
        self.phase       = 'stage_clear'
        self._phase_time = pygame.time.get_ticks()
        self.enemy_bullets.empty()
        self.player_bullets.empty()
        self.items_grp.empty()

    def _advance(self):
        if self.stage < TOTAL_STAGES - 1:
            self.stage += 1
            self._start_stage()
        else:
            self.high_score = max(self.high_score, self.score)
            self.state = 'victory'

    def _player_die(self):
        self.lives -= 1
        if self.lives <= 0:
            self.high_score = max(self.high_score, self.score)
            self.state = 'game_over'
            return
        self.player.reset_power()
        self._pre_respawn_phase = self.phase
        self.phase              = 'respawning'
        self._respawn_time      = pygame.time.get_ticks()
        self.enemy_bullets.empty()
        self.player.rect.centerx = SCREEN_WIDTH // 2
        self.player.rect.bottom  = SCREEN_HEIGHT - 20

    def use_bomb(self):
        if self.bombs <= 0:
            return
        self.bombs            -= 1
        self._bomb_flash       = 220
        self._bomb_flash_start = pygame.time.get_ticks()
        self.enemy_bullets.empty()
        for e in list(self.enemies_grp):
            self.score += e.score_value
            e.kill()
        for lt in list(self.lt_grp):
            self.score += lt.score_value
            lt.kill()
        if self.boss and self.boss.take_hit(15):
            self.score += self.boss.score_value
            self.boss.kill()
            self.boss = None
            self._stage_clear()

    # ───────────────────────── event ─────────────────────────────────────────

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        k = event.key

        if self.state == 'menu':
            if k in (pygame.K_RETURN, pygame.K_SPACE):
                self.start_game()

        elif self.state == 'playing':
            if k == pygame.K_z and self.phase not in ('boss_warning', 'stage_clear', 'respawning'):
                self.use_bomb()

        elif self.state in ('game_over', 'victory'):
            if k in (pygame.K_RETURN, pygame.K_r):
                self.start_game()
            elif k == pygame.K_ESCAPE:
                self.state = 'menu'

    # ───────────────────────── update ────────────────────────────────────────

    def update(self):
        self._scroll_stars()
        if self.state != 'playing':
            return

        now = pygame.time.get_ticks()

        # Bomb flash fade
        if self._bomb_flash > 0:
            elapsed          = now - self._bomb_flash_start
            self._bomb_flash = max(0, 220 - int(elapsed * 220 / BOMB_FLASH_MS))

        if   self.phase == 'wave':          self._update_wave(now)
        elif self.phase == 'lieutenant':    self._update_lieutenant(now)
        elif self.phase == 'boss_warning':  self._update_boss_warning(now)
        elif self.phase == 'boss':          self._update_common(now)
        elif self.phase == 'stage_clear':
            if now - self._phase_time >= STAGE_CLEAR_MS:
                self._advance()
        elif self.phase == 'respawning':
            if now - self._respawn_time >= RESPAWN_DELAY_MS:
                self.bombs = PLAYER_BOMBS
                self.player.activate_invincible()
                self.phase = self._pre_respawn_phase

    def _scroll_stars(self):
        self._stars = [(x, (y + 0.3 + s * 0.2) % SCREEN_HEIGHT, s)
                       for x, y, s in self._stars]

    def _update_wave(self, now):
        if len(self.enemies_grp) == 0 and self._wave_num > 0:
            if self._next_wave_time is None:
                self._next_wave_time = now + NEXT_WAVE_DELAY_MS
            elif now >= self._next_wave_time:
                self._next_wave_time = None
                if self._wave_num >= self._total_waves:
                    self._start_lieutenant_phase()
                    return
                else:
                    self._spawn_wave()
        self._update_formation()
        self._update_common(now)

    def _update_lieutenant(self, now):
        if self._lt_spawned < LIEUTENANT_COUNT and len(self.lt_grp) == 0:
            if now - self._lt_spawn_time >= LT_SPAWN_MS:
                self._spawn_lieutenant()
        self.lt_grp.update()
        self._update_common(now)
        if self._lt_spawned >= LIEUTENANT_COUNT and len(self.lt_grp) == 0:
            self._start_boss_warning()

    def _update_boss_warning(self, now):
        if now - self._phase_time >= BOSS_WARNING_MS:
            self._spawn_boss()
        if self.player:
            self.player.update()

    def _update_formation(self):
        if not self.enemies_grp:
            return
        ratio = len(self.enemies_grp) / self._initial_wave_count
        sp    = ENEMY_SPEED[self.stage] * (1 + (1 - ratio) * 0.8)

        drop = False
        for e in self.enemies_grp:
            nx = e.rect.x + self._form_dir * sp
            if self._form_dir > 0 and nx + e.rect.width > SCREEN_WIDTH - 10:
                drop = True; break
            if self._form_dir < 0 and nx < 10:
                drop = True; break

        if drop:
            self._form_dir *= -1
            for e in self.enemies_grp:
                e.rect.y += 15
        else:
            for e in self.enemies_grp:
                e.rect.x += int(self._form_dir * sp)

    def _update_common(self, now):
        """Updates player, boss, bullets, items, shooting, and collisions."""
        if self.player:
            self.player.update()
            if pygame.key.get_pressed()[pygame.K_SPACE]:
                self.player.shoot(self.player_bullets)

        if self.boss:
            self.boss.update()
            p_rect = self.player.rect if self.player else pygame.Rect(400, 500, 0, 0)
            for b in self.boss.try_shoot(p_rect):
                self.enemy_bullets.add(b)

        self.player_bullets.update()
        self.enemy_bullets.update()
        self.items_grp.update()

        if self.player:
            p_rect = self.player.rect
            for e in list(self.enemies_grp):
                b = e.try_shoot(p_rect)
                if b:
                    self.enemy_bullets.add(b)
            for lt in list(self.lt_grp):
                b = lt.try_shoot(p_rect)
                if b:
                    self.enemy_bullets.add(b)

        self._handle_collisions()

    def _handle_collisions(self):
        if not self.player:
            return

        # Player bullets → regular enemies
        for e, _ in pygame.sprite.groupcollide(self.enemies_grp, self.player_bullets, False, True).items():
            if e.take_hit():
                self.score += e.score_value
                e.kill()

        # Player bullets → lieutenants
        for lt, _ in pygame.sprite.groupcollide(self.lt_grp, self.player_bullets, False, True).items():
            if lt.take_hit():
                self.score += lt.score_value
                for pos in lt.drop_items():
                    item = PowerUp(*pos) if random.random() < 0.6 else BombItem(*pos)
                    self.items_grp.add(item)
                lt.kill()

        # Player bullets → boss
        if self.boss:
            hits = pygame.sprite.spritecollide(self.boss, self.player_bullets, True)
            if hits and self.boss.take_hit(len(hits)):
                self.score += self.boss.score_value
                self.boss.kill()
                self.boss = None
                self._stage_clear()

        # Enemy hits player
        if self.player.can_be_hit:
            if (pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)
                    or pygame.sprite.spritecollide(self.player, self.enemies_grp, False)
                    or pygame.sprite.spritecollide(self.player, self.lt_grp,      False)):
                self._player_die()
                return

        # Player collects items
        for item in pygame.sprite.spritecollide(self.player, self.items_grp, True):
            if isinstance(item, PowerUp):
                self.player.activate_powerup()
            else:
                self.bombs = min(self.bombs + 1, 8)

    # ───────────────────────── draw ──────────────────────────────────────────

    def draw(self):
        self.screen.fill(DARK_GRAY)
        self._draw_stars()

        if   self.state == 'menu':      self._draw_menu()
        elif self.state == 'playing':   self._draw_playing()
        elif self.state == 'game_over': self._draw_overlay("GAME OVER", RED)
        elif self.state == 'victory':   self._draw_overlay("VICTORY!", GOLD)

        pygame.display.flip()

    def _draw_stars(self):
        for x, y, s in self._stars:
            b = 100 + s * 50
            pygame.draw.circle(self.screen, (b, b, b), (int(x), int(y)), max(1, s // 2))

    def _draw_menu(self):
        t = self._f_large.render("SHOOTING GAME", True, CYAN)
        self.screen.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 120))

        sub = self._f_medium.render("슈팅 게임", True, YELLOW)
        self.screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 200))

        for i, line in enumerate([
            "방향키 / WASD  :  이동",
            "SPACE  :  발사",
            "Z  :  폭탄 사용 (화면 전체 소탕)",
            "ENTER  :  게임 시작",
        ]):
            s = self._f_small.render(line, True, WHITE)
            self.screen.blit(s, (SCREEN_WIDTH // 2 - s.get_width() // 2, 310 + i * 40))

        blink = GREEN if (pygame.time.get_ticks() // 500) % 2 else GRAY
        st = self._f_medium.render("PRESS  ENTER  TO  START", True, blink)
        self.screen.blit(st, (SCREEN_WIDTH // 2 - st.get_width() // 2, 490))

        if self.high_score:
            hs = self._f_small.render(f"HIGH SCORE:  {self.high_score:,}", True, GOLD)
            self.screen.blit(hs, (SCREEN_WIDTH // 2 - hs.get_width() // 2, 555))

    def _draw_playing(self):
        self.enemies_grp.draw(self.screen)
        self.lt_grp.draw(self.screen)
        self.boss_grp.draw(self.screen)
        self.player_bullets.draw(self.screen)
        self.enemy_bullets.draw(self.screen)
        self.items_grp.draw(self.screen)
        if self.player:
            self.screen.blit(self.player.image, self.player.rect)

        if self.boss:
            self.boss.draw_hp_bar(self.screen)

        self._draw_hud()
        self._draw_phase_overlay()

        # Bomb flash
        if self._bomb_flash > 0:
            surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            surf.set_alpha(self._bomb_flash)
            surf.fill(WHITE)
            self.screen.blit(surf, (0, 0))

    def _draw_hud(self):
        # Top-left: wave / lieutenant info
        if self.phase == 'wave':
            info = self._f_tiny.render(f"WAVE  {self._wave_num} / {self._total_waves}", True, GRAY)
            self.screen.blit(info, (10, 10))
        elif self.phase == 'lieutenant':
            info = self._f_tiny.render(f"소대장  {len(self.lt_grp)} / {LIEUTENANT_COUNT}", True, ORANGE)
            self.screen.blit(info, (10, 10))

        # Top-center: stage
        st = self._f_small.render(f"STAGE  {self.stage + 1}", True, YELLOW)
        self.screen.blit(st, (SCREEN_WIDTH // 2 - st.get_width() // 2, 10))

        # Top-right: score
        sc = self._f_small.render(f"SCORE  {self.score:,}", True, WHITE)
        self.screen.blit(sc, (SCREEN_WIDTH - sc.get_width() - 10, 10))

        # Bottom-left: ship icons (lives)
        lbl = self._f_tiny.render("SHIP", True, GRAY)
        self.screen.blit(lbl, (10, SCREEN_HEIGHT - 40))
        for i in range(self.lives):
            x = 55 + i * 28
            y = SCREEN_HEIGHT - 34
            pygame.draw.polygon(self.screen, GREEN,
                                [(x + 10, y), (x, y + 20), (x + 20, y + 20)])

        # Bottom-right: bomb icons
        blbl = self._f_tiny.render("BOMB", True, GRAY)
        self.screen.blit(blbl, (SCREEN_WIDTH - 175, SCREEN_HEIGHT - 40))
        for i in range(self.bombs):
            cx = SCREEN_WIDTH - 130 + i * 22
            cy = SCREEN_HEIGHT - 24
            pygame.draw.circle(self.screen, BLUE, (cx, cy), 8)
            pygame.draw.circle(self.screen, CYAN, (cx - 2, cy - 2), 3)

    def _draw_phase_overlay(self):
        now = pygame.time.get_ticks()

        if self.phase == 'boss_warning':
            if (now // 300) % 2 == 0:
                w = self._f_large.render("!! BOSS !!", True, RED)
                self.screen.blit(w, (SCREEN_WIDTH // 2 - w.get_width() // 2,
                                     SCREEN_HEIGHT // 2 - 50))
                s = self._f_medium.render(f"STAGE  {self.stage + 1}  BOSS", True, ORANGE)
                self.screen.blit(s, (SCREEN_WIDTH // 2 - s.get_width() // 2,
                                     SCREEN_HEIGHT // 2 + 20))

        elif self.phase == 'stage_clear':
            c = self._f_large.render(f"STAGE  {self.stage + 1}  CLEAR!", True, GOLD)
            self.screen.blit(c, (SCREEN_WIDTH // 2 - c.get_width() // 2,
                                 SCREEN_HEIGHT // 2 - 36))

        elif self.phase == 'respawning':
            if (now // 400) % 2 == 0:
                r = self._f_medium.render("RESPAWNING...", True, CYAN)
                self.screen.blit(r, (SCREEN_WIDTH // 2 - r.get_width() // 2,
                                     SCREEN_HEIGHT // 2))

    def _draw_overlay(self, title, color):
        t = self._f_large.render(title, True, color)
        self.screen.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 170))

        sc = self._f_medium.render(f"SCORE:  {self.score:,}", True, WHITE)
        self.screen.blit(sc, (SCREEN_WIDTH // 2 - sc.get_width() // 2, 270))

        hs = self._f_small.render(f"HIGH SCORE:  {self.high_score:,}", True, GOLD)
        self.screen.blit(hs, (SCREEN_WIDTH // 2 - hs.get_width() // 2, 340))

        blink = WHITE if (pygame.time.get_ticks() // 600) % 2 else GRAY
        retry = self._f_small.render("ENTER: 재시작     ESC: 메뉴", True, blink)
        self.screen.blit(retry, (SCREEN_WIDTH // 2 - retry.get_width() // 2, 430))

    # ───────────────────────── main loop ─────────────────────────────────────

    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE and self.state == 'playing':
                        self.state = 'menu'
                    else:
                        self.handle_event(event)
            self.update()
            self.draw()
            self.clock.tick(FPS)
