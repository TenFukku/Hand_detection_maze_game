import cv2
import mediapipe as mp
import time

# ================== SETUP ==================
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

last_gesture_time = 0
COOLDOWN = 0.8  # giây

# ================== HÀM CHECK NGÓN ==================
def detect_gesture(hand_landmarks):
    """
    Trả về: LEFT, RIGHT, UP, DOWN hoặc None
    Quy ước:
    👍  Thumb  -> LEFT
    🤙  Pinky  -> RIGHT
    ☝️  Index  -> UP
    ✊  Fist   -> DOWN
    """

    lm = hand_landmarks.landmark

    # Tip landmarks
    thumb_tip = lm[4]
    thumb_ip = lm[3]

    index_tip = lm[8]
    index_pip = lm[6]

    middle_tip = lm[12]
    middle_pip = lm[10]

    ring_tip = lm[16]
    ring_pip = lm[14]

    pinky_tip = lm[20]
    pinky_pip = lm[18]

    # Tay phải + đã flip camera
    thumb_up = thumb_tip.x < thumb_ip.x
    index_up = index_tip.y < index_pip.y
    middle_up = middle_tip.y < middle_pip.y
    ring_up = ring_tip.y < ring_pip.y
    pinky_up = pinky_tip.y < pinky_pip.y

    fingers = {
        "thumb": thumb_up,
        "index": index_up,
        "middle": middle_up,
        "ring": ring_up,
        "pinky": pinky_up
    }

    # ================== LOGIC CỬ CHỈ ==================
    if fingers["thumb"] and not any([fingers["index"], fingers["middle"], fingers["ring"], fingers["pinky"]]):
        return "LEFT"

    if fingers["pinky"] and not any([fingers["thumb"], fingers["index"], fingers["middle"], fingers["ring"]]):
        return "RIGHT"

    if fingers["index"] and not any([fingers["thumb"], fingers["middle"], fingers["ring"], fingers["pinky"]]):
        return "UP"

    if not any(fingers.values()):
        return "DOWN"

    return None


# ================== MAIN LOOP ==================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Flip camera như gương
    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    gesture_text = ""

    if result.multi_hand_landmarks and result.multi_handedness:
        hand_label = result.multi_handedness[0].classification[0].label

        # Chỉ nhận tay phải
        if hand_label == "Right":
            hand_landmarks = result.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            gesture = detect_gesture(hand_landmarks)
            current_time = time.time()

            if gesture and current_time - last_gesture_time > COOLDOWN:
                print("DETECTED:", gesture)
                last_gesture_time = current_time
                gesture_text = gesture

    # Hiển thị text
    cv2.putText(
        frame,
        gesture_text,
        (30, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0, 255, 0),
        3
    )

    cv2.imshow("Hand Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()
