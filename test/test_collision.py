import pygame
import sys

# ================== CONFIG ==================
DEBUG = True
COLS = 35
ROWS = 19
SCALE_RATIO = 0.75

# ===== COLLISION MAP =====
COLLISION_MAP = [
    [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0],
    [0,1,0,0,0,1,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0],
    [1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1], 
    [0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0], 
    [0,1,1,1,0,1,1,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,0,1,1,1,0,1,1,1,0], 
    [0,0,0,1,0,0,0,1,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,0,0], 
    [0,1,0,1,1,1,0,1,1,1,0,1,1,1,0,0,0,0,0,0,0,1,1,1,0,1,1,1,0,1,1,1,0,1,0], 
    [0,1,0,1,0,0,0,0,0,1,0,0,0,0,0,1,1,1,1,1,0,0,0,0,0,1,0,0,0,0,0,1,0,1,0], 
    [0,1,0,1,0,1,1,1,0,1,1,1,0,1,0,0,0,0,0,0,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0], 
    [0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0], 
    [0,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,0], 
    [0,1,0,0,0,1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,1,0,0,0,1,0], 
    [0,1,1,1,0,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0,1,1,1,0], 
    [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0],
    [1,1,0,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0,1,1], 
    [0,0,0,1,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,1,0,0,0], 
    [0,1,1,1,0,1,1,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,0,1,0,1,1,1,0,1,1,1,0], 
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
]

# ================== INIT ==================
pygame.init()

# ----- LOAD BACKGROUND (GỐC) -----
maze_raw = pygame.image.load("backgrounds/background2.png")
RAW_W, RAW_H = maze_raw.get_size()

# ----- SCALE 80% -----
GAME_WIDTH  = int(RAW_W * SCALE_RATIO)
GAME_HEIGHT = int(RAW_H * SCALE_RATIO)

# ----- GRID LÀM CHUẨN -----
CELL_W = round(GAME_WIDTH / COLS)
CELL_H = round(GAME_HEIGHT / ROWS)

GAME_WIDTH  = CELL_W * COLS
GAME_HEIGHT = CELL_H * ROWS

# ----- CREATE WINDOW -----
screen = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
pygame.display.set_caption("Collision Grid Debug")

# ----- SCALE BACKGROUND THEO GRID -----
maze_img = pygame.transform.smoothscale(
    maze_raw,
    (GAME_WIDTH, GAME_HEIGHT)
)

clock = pygame.time.Clock()

# ----- COLLISION BOX (NHỎ HƠN Ô) -----
PAD_X = int(CELL_W * 0.25)
PAD_Y = int(CELL_H * 0.25)

COLLIDE_W = CELL_W - PAD_X * 2
COLLIDE_H = CELL_H - PAD_Y * 2

# ================== MAIN LOOP ==================
while True:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_d:
                DEBUG = not DEBUG

    # ===== DRAW BACKGROUND =====
    screen.blit(maze_img, (0, 0))

    if DEBUG:
        for y in range(ROWS):
            for x in range(COLS):
                if COLLISION_MAP[y][x] == 1:

                    # ===== DEFAULT =====
                    collide_x = x * CELL_W + PAD_X
                    collide_y = y * CELL_H + PAD_Y
                    collide_w = COLLIDE_W
                    collide_h = COLLIDE_H

                    # # ===== TOP ROW (TƯỜNG MỎNG) =====
                    # if y == 0:
                    #     collide_y = y * CELL_H + CELL_H * 0.5
                    #     collide_h = CELL_H * 0.5

                    # # ===== BOTTOM ROW (TƯỜNG MỎNG) =====
                    # elif y == ROWS - 1:
                    #     collide_y = y * CELL_H
                    #     collide_h = CELL_H * 0.5

                    overlay = pygame.Surface((int(collide_w), int(collide_h)))
                    overlay.set_alpha(150)
                    overlay.fill((0, 120, 255))  # xanh dương

                    screen.blit(overlay, (int(collide_x), int(collide_y)))

    pygame.display.flip()
