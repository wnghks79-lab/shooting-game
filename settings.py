# Screen
SCREEN_WIDTH  = 800
SCREEN_HEIGHT = 600
FPS           = 60
TITLE         = "슈팅 게임"

# Colors
BLACK      = (0,   0,   0  )
WHITE      = (255, 255, 255)
RED        = (220, 50,  50 )
GREEN      = (50,  220, 50 )
BLUE       = (50,  100, 220)
YELLOW     = (255, 220, 0  )
CYAN       = (0,   220, 255)
ORANGE     = (255, 140, 0  )
PURPLE     = (160, 50,  200)
GRAY       = (150, 150, 150)
DARK_GRAY  = (28,  28,  42 )
GOLD       = (255, 200, 0  )
LIGHT_BLUE = (100, 180, 255)
PINK       = (255, 100, 160)

# Player
PLAYER_SPEED       = 5
PLAYER_LIVES       = 4
PLAYER_BOMBS       = 4
PLAYER_SHOOT_MS    = 280   # ms between shots
PLAYER_INVINCIBLE_MS = 3000
PLAYER_W = 44
PLAYER_H = 48

# Bullets
PLAYER_BULLET_SPEED = 13
PLAYER_BULLET_W     = 5
PLAYER_BULLET_H     = 14
ENEMY_BULLET_SPEED  = 4
ENEMY_BULLET_W      = 6
ENEMY_BULLET_H      = 12

# Stage
TOTAL_STAGES           = 4
STAGE_ENEMY_WAVES      = [3, 4, 5, 6]    # waves per stage
STAGE_ENEMIES_PER_WAVE = [6, 7, 8, 10]   # enemies per wave
LIEUTENANT_COUNT       = 10               # per stage

# Enemy stats  [stage 0-3]
ENEMY_HP       = [1,    1,    2,    2   ]
ENEMY_SPEED    = [1.5,  2.0,  2.5,  3.0 ]
ENEMY_SHOOT_MS = [2500, 2000, 1500, 1100]
ENEMY_SCORE    = [100,  150,  200,  300 ]

# Lieutenant stats
LT_HP       = [5,    8,    13,   20  ]
LT_SPEED    = [2.0,  2.5,  3.0,  3.5 ]
LT_SHOOT_MS = [1400, 1100, 850,  650 ]
LT_SCORE    = [500,  750,  1200, 2000]

# Boss stats
BOSS_HP       = [35,   60,   95,   150 ]
BOSS_SPEED    = [2.0,  2.5,  3.0,  3.5 ]
BOSS_SHOOT_MS = [1100, 850,  650,  450 ]
BOSS_SCORE    = [3000, 5500, 9000, 18000]
BOSS_W        = [80,   90,   100,  120 ]
BOSS_H        = [70,   80,   90,   100 ]

# Items
ITEM_SPEED          = 2.5
ITEM_LIFETIME_MS    = 8000

# Timing
BOSS_WARNING_MS    = 2500
STAGE_CLEAR_MS     = 3000
LT_SPAWN_MS        = 800    # delay between lieutenant spawns
NEXT_WAVE_DELAY_MS = 1200   # delay between waves
RESPAWN_DELAY_MS   = 1500   # pause after death before respawn
BOMB_FLASH_MS      = 500
