import cv2
import mediapipe as mp
import pygame
import time

# ================== MEDIAPIPE SETUP ==================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# ================== GAME SETUP ==================
pygame.init()
CELL_SIZE = 60
MAZE = [
    [1,1,1,1,1,1,1],
    [1,0,0,0,1,0,1],
    [1,0,1,0,1,0,1],
    [1,0,1,0,0,0,1],
    [1,0,1,1,1,0,1],
    [1,0,0,0,0,0,1],
    [1,1,1,1,1,1,1],
]

ROWS = len(MAZE)
COLS = len(MAZE[0])
WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hand Gesture Maze Game")

player_pos = [1, 1]
goal_pos = [5, 5]

clock = pygame.time.Clock()
last_move_time = 0
MOVE_COOLDOWN = 0.25

# ================== GESTURE LOGIC ==================
def finger_up(landmarks, tip, pip):
    return landmarks[tip].y < landmarks[pip].y

def detect_gesture(hand_landmarks):
    lm = hand_landmarks.landmark

    thumb = lm[4].x > lm[3].x
    index = finger_up(lm, 8, 6)
    middle = finger_up(lm, 12, 10)
    ring = finger_up(lm, 16, 14)
    pinky = finger_up(lm, 20, 18)

    # 👊 Nắm tay → lùi
    if not index and not middle and not ring and not pinky:
        return "DOWN"

    # ☝️ Trỏ → tiến
    if index and not middle and not ring and not pinky:
        return "UP"

    # 👍 Cái → trái
    if thumb and not index and not middle and not ring and not pinky:
        return "LEFT"

    # 🤙 Út → phải
    if pinky and not index and not middle and not ring:
        return "RIGHT"

    return None

# ================== MOVE ==================
def move_player(direction):
    x, y = player_pos
    nx, ny = x, y

    if direction == "UP":
        ny -= 1
    elif direction == "DOWN":
        ny += 1
    elif direction == "LEFT":
        nx -= 1
    elif direction == "RIGHT":
        nx += 1

    if MAZE[ny][nx] == 0:
        player_pos[0] = nx
        player_pos[1] = ny

# ================== DRAW ==================
def draw_maze():
    for y in range(ROWS):
        for x in range(COLS):
            rect = pygame.Rect(x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if MAZE[y][x] == 1:
                pygame.draw.rect(screen, (40,40,40), rect)
            else:
                pygame.draw.rect(screen, (220,220,220), rect)

    # Goal
    gx, gy = goal_pos
    pygame.draw.rect(screen, (255,0,0),
                     (gx*CELL_SIZE, gy*CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Player
    px, py = player_pos
    pygame.draw.rect(screen, (0,120,255),
                     (px*CELL_SIZE, py*CELL_SIZE, CELL_SIZE, CELL_SIZE))

# ================== MAIN LOOP ==================
cap = cv2.VideoCapture(0)
running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        hand_landmarks = result.multi_hand_landmarks[0]
        gesture = detect_gesture(hand_landmarks)

        now = time.time()
        if gesture and now - last_move_time > MOVE_COOLDOWN:
            move_player(gesture)
            last_move_time = now

    # DRAW GAME
    screen.fill((0,0,0))
    draw_maze()
    pygame.display.flip()

    # WIN CHECK
    if player_pos == goal_pos:
        print("🎉 YOU WIN!")
        time.sleep(2)
        running = False

    # SHOW CAMERA
    cv2.imshow("Camera", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
pygame.quit()
