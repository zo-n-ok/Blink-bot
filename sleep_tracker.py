import cv2
import mediapipe as mp
import numpy as np
import serial
import time

# Arduino
arduino = serial.Serial('COM3', 9600)
time.sleep(2)

# Mediapipe
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Eye aspect
def eye_aspect_ratio(eye_landmarks):
    vertical1 = ((eye_landmarks[1][0] - eye_landmarks[5][0])**2 + (eye_landmarks[1][1] - eye_landmarks[5][1])**2)**0.5
    vertical2 = ((eye_landmarks[2][0] - eye_landmarks[4][0])**2 + (eye_landmarks[2][1] - eye_landmarks[4][1])**2)**0.5
    horizontal = ((eye_landmarks[0][0] - eye_landmarks[3][0])**2 + (eye_landmarks[0][1] - eye_landmarks[3][1])**2)**0.5
    return (vertical1 + vertical2) / (2.0 * horizontal)

# Define eye
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

# Draw
def draw_eye_rectangle(frame, left_eye, right_eye, eye_status):
    # min/max
    x_min = min([point[0] for point in left_eye + right_eye])
    y_min = min([point[1] for point in left_eye + right_eye])
    x_max = max([point[0] for point in left_eye + right_eye])
    y_max = max([point[1] for point in left_eye + right_eye])

    scale_factor = 1.2  # 20%

    # coordinates
    width = x_max - x_min
    height = y_max - y_min

    x_min = int(x_min - width * (scale_factor - 1) / 2)
    y_min = int(y_min - height * (scale_factor - 1) / 2)
    x_max = int(x_max + width * (scale_factor - 1) / 2)
    y_max = int(y_max + height * (scale_factor - 1) / 2)

    # sleeping or awake
    color = (0, 255, 0) if eye_status == 'awake' else (0, 0, 255)

    # Draw the color
    cv2.rectangle(frame, (x_min, y_min), (x_max, y_max), color, 2)

# Capture video
cap = cv2.VideoCapture(1)
sleep_counter = 0
is_sleeping = False

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            left_eye = [(int(face_landmarks.landmark[i].x * frame.shape[1]), int(face_landmarks.landmark[i].y * frame.shape[0])) for i in LEFT_EYE]
            right_eye = [(int(face_landmarks.landmark[i].x * frame.shape[1]), int(face_landmarks.landmark[i].y * frame.shape[0])) for i in RIGHT_EYE]

            left_eye_ratio = eye_aspect_ratio(left_eye)
            right_eye_ratio = eye_aspect_ratio(right_eye)
            eye_ratio = (left_eye_ratio + right_eye_ratio) / 2

            # Detect closed eyes
            if eye_ratio < 0.25:
                sleep_counter += 1
            else:
                sleep_counter = 0
                is_sleeping = False

            # Trigger alarm
            if sleep_counter > 30 and not is_sleeping:
                print("😴 Sleeping detected!")
                arduino.write(b'R')  # LED
                is_sleeping = True

            # if eyes open
            if not is_sleeping:
                arduino.write(b'G')

            # enlarged
            eye_status = 'sleeping' if is_sleeping else 'awake'
            draw_eye_rectangle(frame, left_eye, right_eye, eye_status)

    cv2.imshow("Sleep Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
