import cv2
import mediapipe as mp
import numpy as np
import math
import pyautogui
import ctypes

# Setup for MediaPipe 
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

class VolumeController:
    def __init__(self):
        devices = ctypes.windll.winmm.waveOutGetNumDevs()
    def volume_up(self):
        pyautogui.press("volumeup")
    def volume_down(self):
        pyautogui.press("volumedown")

vc = VolumeController()

# Start webcam
cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    h, w, c = img.shape
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((id, cx, cy))
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            # Thumb tip (4) and Index tip (8)
            x1, y1 = lmList[4][1], lmList[4][2]
            x2, y2 = lmList[8][1], lmList[8][2]

            # Draw points and line
            cv2.circle(img, (x1, y1), 8, (255, 0, 0), -1)
            cv2.circle(img, (x2, y2), 8, (255, 0, 0), -1)
            cv2.line(img, (x1, y1), (x2, y2), (255, 255, 0), 2)

            # Distance between fingers
            dist = math.hypot(x2 - x1, y2 - y1)

            if dist < 40:
                vc.volume_down()
            elif dist > 150:
                vc.volume_up()

            # Display distance on screen
            cv2.putText(img, f"Dist: {int(dist)}", (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

    cv2.imshow("Hand Volume Control", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
