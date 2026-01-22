import cv2
import mediapipe as mp
import time
import threading

class HandGestureController:
    def __init__(self, cooldown=0.4):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        self.mp_draw = mp.solutions.drawing_utils

        self.cap = cv2.VideoCapture(0)
        # Set buffer size to 1 to always get latest frame
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        self.last_gesture_time = 0
        self.COOLDOWN = cooldown
        self.current_gesture = None
        self.lock = threading.Lock()

    # ================== CHECK CỬ CHỈ ==================
    def detect_gesture(self, hand_landmarks):
        lm = hand_landmarks.landmark

        thumb_up  = lm[4].x < lm[3].x
        index_up  = lm[8].y < lm[6].y
        middle_up = lm[12].y < lm[10].y
        ring_up   = lm[16].y < lm[14].y
        pinky_up  = lm[20].y < lm[18].y

        fingers = [thumb_up, index_up, middle_up, ring_up, pinky_up]

        if thumb_up and not any(fingers[1:]):
            return "LEFT"

        if pinky_up and not any(fingers[:4]):
            return "RIGHT"

        if index_up and not any([thumb_up, middle_up, ring_up, pinky_up]):
            return "UP"

        if not any(fingers):
            return "DOWN"

        return None

    # ================== API CHO GAME ==================
    def get_direction(self):
        """Non-blocking method to get current direction"""
        ret, frame = self.cap.read()
        if not ret:
            return None

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(rgb)

        direction = None

        if result.multi_hand_landmarks and result.multi_handedness:
            hand_label = result.multi_handedness[0].classification[0].label

            if hand_label == "Right":
                hand_landmarks = result.multi_hand_landmarks[0]
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )

                gesture = self.detect_gesture(hand_landmarks)
                now = time.time()

                if gesture and now - self.last_gesture_time > self.COOLDOWN:
                    with self.lock:
                        self.current_gesture = gesture
                        self.last_gesture_time = now

        # DEBUG WINDOW (có thể tắt sau)
        if self.current_gesture:
            cv2.putText(
                frame,
                self.current_gesture,
                (30, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                (0, 255, 0),
                3
            )

        cv2.imshow("Hand Gesture", frame)
        cv2.waitKey(1)

        with self.lock:
            return self.current_gesture

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()
