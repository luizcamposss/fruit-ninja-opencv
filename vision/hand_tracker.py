import os
import time
import urllib.request

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")

import cv2
import mediapipe as mp


class HandTracker:
    MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    MODEL_PATH = os.path.join("assets", "models", "hand_landmarker.task")

    def __init__(self, width=1280, height=720, process_width=640):
        self.width = width
        self.height = height
        self.process_width = process_width
        self.mode = None
        self.last_timestamp_ms = 0
        self.smoothed_index = None
        self.smoothing = 0.38

        if hasattr(mp, "solutions"):
            self._init_solutions_api()
        else:
            self._init_tasks_api()

    def _init_solutions_api(self):
        self.mode = "solutions"
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )

    def _init_tasks_api(self):
        self.mode = "tasks"
        self._ensure_tasks_model()

        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision

        base_options = python.BaseOptions(model_asset_path=self.MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def _ensure_tasks_model(self):
        if os.path.exists(self.MODEL_PATH):
            return

        os.makedirs(os.path.dirname(self.MODEL_PATH), exist_ok=True)
        print("Baixando modelo MediaPipe Hand Landmarker...")
        try:
            urllib.request.urlretrieve(self.MODEL_URL, self.MODEL_PATH)
        except Exception as exc:
            raise RuntimeError(
                "Nao foi possivel baixar o modelo de mao do MediaPipe. "
                "Use Python 3.11 com mediapipe==0.10.14 ou baixe manualmente "
                f"{self.MODEL_URL} para {self.MODEL_PATH}."
            ) from exc

    def detect_index_finger(self, frame):
        finger_position, _, _ = self.detect(frame)
        return finger_position

    def detect(self, frame):
        rgb = self._prepare_rgb(frame)
        if self.mode == "tasks":
            return self._detect_tasks(frame, rgb)

        result = self.hands.process(rgb)

        if not result.multi_hand_landmarks:
            self.smoothed_index = None
            return None, False, 0

        finger_position = None
        closed_hands = 0
        open_hands = 0
        for hand_landmarks in result.multi_hand_landmarks:
            is_fist = self._is_fist_closed(hand_landmarks.landmark)
            if is_fist:
                closed_hands += 1
            else:
                open_hands += 1

            if finger_position is None:
                index_tip = hand_landmarks.landmark[8]
                x = int(index_tip.x * self.width)
                y = int(index_tip.y * self.height)
                finger_position = self._smooth_position((x, y))

            self._draw_landmarks(frame, hand_landmarks.landmark, is_fist)

        return finger_position, open_hands, closed_hands

    def _detect_tasks(self, frame, rgb):
        timestamp_ms = int(time.time() * 1000)
        if timestamp_ms <= self.last_timestamp_ms:
            timestamp_ms = self.last_timestamp_ms + 1
        self.last_timestamp_ms = timestamp_ms

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self.detector.detect_for_video(mp_image, timestamp_ms)

        if not result.hand_landmarks:
            self.smoothed_index = None
            return None, False, 0

        finger_position = None
        closed_hands = 0
        open_hands = 0
        for hand_landmarks in result.hand_landmarks:
            is_fist = self._is_fist_closed(hand_landmarks)
            if is_fist:
                closed_hands += 1
            else:
                open_hands += 1

            if finger_position is None:
                index_tip = hand_landmarks[8]
                x = int(index_tip.x * self.width)
                y = int(index_tip.y * self.height)
                finger_position = self._smooth_position((x, y))

            self._draw_landmarks(frame, hand_landmarks, is_fist)

        return finger_position, open_hands, closed_hands

    def _smooth_position(self, position):
        if self.smoothed_index is None:
            self.smoothed_index = position
            return position

        sx, sy = self.smoothed_index
        x, y = position
        alpha = self.smoothing
        smoothed = (
            int(sx * (1.0 - alpha) + x * alpha),
            int(sy * (1.0 - alpha) + y * alpha),
        )
        self.smoothed_index = smoothed
        return smoothed

    def _prepare_rgb(self, frame):
        if frame.shape[1] > self.process_width:
            ratio = self.process_width / frame.shape[1]
            process_height = int(frame.shape[0] * ratio)
            frame = cv2.resize(frame, (self.process_width, process_height), interpolation=cv2.INTER_AREA)
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    def _is_fist_closed(self, landmarks):
        # A hand is considered closed when most fingers bend toward the palm.
        # This heuristic is intentionally simple for real-time webcam play.
        finger_joints = [
            (8, 6),    # index fingertip and PIP
            (12, 10),  # middle
            (16, 14),  # ring
            (20, 18),  # pinky
        ]
        wrist = landmarks[0]
        middle_mcp = landmarks[9]
        palm_size = self._landmark_distance(wrist, middle_mcp)
        folded = 0

        for tip_index, pip_index in finger_joints:
            tip = landmarks[tip_index]
            pip = landmarks[pip_index]
            tip_near_palm = self._landmark_distance(tip, wrist) < palm_size * 1.45
            tip_below_joint = tip.y > pip.y
            if tip_near_palm or tip_below_joint:
                folded += 1

        return folded >= 3

    def _landmark_distance(self, a, b):
        dx = a.x - b.x
        dy = a.y - b.y
        dz = getattr(a, "z", 0.0) - getattr(b, "z", 0.0)
        return (dx * dx + dy * dy + dz * dz) ** 0.5

    def _draw_landmarks(self, frame, hand_landmarks, is_fist=False):
        connections = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17),
        ]
        points = [
            (int(landmark.x * self.width), int(landmark.y * self.height))
            for landmark in hand_landmarks
        ]

        color = (70, 180, 255) if is_fist else (80, 235, 130)
        for start, end in connections:
            cv2.line(frame, points[start], points[end], color, 2, cv2.LINE_AA)

        for index in (0, 5, 8, 9, 12, 13, 16, 17, 20):
            cv2.circle(frame, points[index], 4, (255, 255, 255), -1, cv2.LINE_AA)

    def close(self):
        if self.mode == "tasks" and hasattr(self, "detector"):
            self.detector.close()
        elif self.mode == "solutions" and hasattr(self, "hands"):
            self.hands.close()
