import cv2
import numpy as np
import time

# ================== CẤU HÌNH ==================
CELL_SIZE = 80
WALL = 1
PATH = 0
FRIEND = 2

# ================== MAZE MAP ==================
maze = [
    [1,1,1,1,1,1,1],
    [1,0,0,0,2,0,1],
    [1,0,1,1,1,0,1],
    [1,0,0,0,0,0,1],
    [1,0,1,0,1,0,1],
    [1,0,0,2,0,0,1],
    [1,1,1,1,1,1,1],
]

rows = len(maze)
cols = len(maze[0])

# Player start position (row, col)
player_pos = [3, 1]

is_moving = False
MOVE_DELAY = 0.15  # tốc độ di chuyển từng ô

# ================== VẼ MAZE ==================
def draw_maze():
    img = np.zeros((rows * CELL_SIZE, cols * CELL_SIZE, 3), dtype=np.uint8)

    for r in range(rows):
        for c in range(cols):
            x1, y1 = c * CELL_SIZE, r * CELL_SIZE
            x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE

            if maze[r][c] == WALL:
                cv2.rectangle(img, (x1, y1), (x2, y2), (50, 50, 50), -1)
            else:
                cv2.rectangle(img, (x1, y1), (x2, y2), (230, 230, 230), -1)

            if maze[r][c] == FRIEND:
                cv2.circle(
                    img,
                    (x1 + CELL_SIZE//2, y1 + CELL_SIZE//2),
                    CELL_SIZE//4,
                    (0, 200, 0),
                    -1
                )

    # Draw player
    pr, pc = player_pos
    px = pc * CELL_SIZE + CELL_SIZE // 2
    py = pr * CELL_SIZE + CELL_SIZE // 2
    cv2.circle(img, (px, py), CELL_SIZE//3, (200, 50, 50), -1)

    return img

# ================== DI CHUYỂN ==================
def move_player(direction):
    global is_moving
    is_moving = True

    dr, dc = {
        "UP":    (-1, 0),
        "DOWN":  (1, 0),
        "LEFT":  (0, -1),
        "RIGHT": (0, 1)
    }[direction]

    r, c = player_pos

    while True:
        nr, nc = r + dr, c + dc
        if maze[nr][nc] == WALL:
            break

        r, c = nr, nc
        player_pos[0], player_pos[1] = r, c

        frame = draw_maze()
        cv2.imshow("Maze Test", frame)
        cv2.waitKey(1)
        time.sleep(MOVE_DELAY)

    is_moving = False

# ================== MAIN LOOP ==================
while True:
    frame = draw_maze()
    cv2.imshow("Maze Test", frame)

    key = cv2.waitKey(50) & 0xFF

    if not is_moving:
        if key == ord('w'):
            move_player("UP")
        elif key == ord('s'):
            move_player("DOWN")
        elif key == ord('a'):
            move_player("LEFT")
        elif key == ord('d'):
            move_player("RIGHT")

    if key == 27:  # ESC
        break

cv2.destroyAllWindows()
