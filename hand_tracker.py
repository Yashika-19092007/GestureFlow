import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class HandTracker:
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),
        (0, 5), (5, 6), (6, 7), (7, 8),
        (5, 9), (9, 10), (10, 11), (11, 12),
        (9, 13), (13, 14), (14, 15), (15, 16),
        (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)
    ]

    def __init__(self, model_path="hand_landmarker.task", detection_conf=0.75, tracking_conf=0.75):
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=detection_conf,
            min_hand_presence_confidence=detection_conf,
            min_tracking_confidence=tracking_conf
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def detect(self, frame, timestamp_ms):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        results = self.detector.detect_for_video(mp_image, timestamp_ms)
        if results.hand_landmarks:
            return results.hand_landmarks[0]
        return None

    def draw_skeleton(self, frame, landmarks, is_locked=False):
        h, w, _ = frame.shape
        line_color = (120, 120, 120) if is_locked else (0, 220, 110)
        for start_idx, end_idx in self.HAND_CONNECTIONS:
            x1, y1 = int(landmarks[start_idx].x * w), int(landmarks[start_idx].y * h)
            x2, y2 = int(landmarks[end_idx].x * w), int(landmarks[end_idx].y * h)
            cv2.line(frame, (x1, y1), (x2, y2), line_color, 2)

    @staticmethod
    def get_hand_state(landmarks, cam_w, cam_h):
        thumb_diff_x = landmarks[4].x - landmarks[2].x
        return {
            "index_up": landmarks[8].y < landmarks[6].y,
            "middle_up": landmarks[12].y < landmarks[10].y,
            "ring_up": landmarks[16].y < landmarks[14].y,
            "pinky_up": landmarks[20].y < landmarks[18].y,
            "thumb_extended": abs(thumb_diff_x) > 0.055,
            "thumb_diff_x": thumb_diff_x,
            "index_pos": (int(landmarks[8].x * cam_w), int(landmarks[8].y * cam_h)),
            "thumb_pos": (int(landmarks[4].x * cam_w), int(landmarks[4].y * cam_h)),
        }

    def close(self):
        self.detector.close()