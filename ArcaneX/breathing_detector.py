import cv2
import numpy as np


class BreathingDetector:
    def __init__(self):
        self.previous_gray = None
        self.breath_level = 0.0
        self.motion = 0.0

    def update(self, frame, chest_region):
        x1, y1, x2, y2 = map(int, chest_region)

        h, w = frame.shape[:2]

        x1 = max(0, min(x1, w))
        x2 = max(0, min(x2, w))
        y1 = max(0, min(y1, h))
        y2 = max(0, min(y2, h))

        if x2 - x1 < 30 or y2 - y1 < 30:
            self.previous_gray = None
            return self.breath_level

        chest = frame[y1:y2, x1:x2]

        gray = cv2.cvtColor(
            chest,
            cv2.COLOR_BGR2GRAY
        )

        gray = cv2.resize(gray, (120, 100))

        gray = cv2.GaussianBlur(
            gray,
            (5, 5),
            0
        )

        if (
            self.previous_gray is None
            or self.previous_gray.shape != gray.shape
        ):
            self.previous_gray = gray
            return self.breath_level

        flow = cv2.calcOpticalFlowFarneback(
            self.previous_gray,
            gray,
            None,
            0.5,
            2,
            12,
            2,
            5,
            1.1,
            0
        )

        self.previous_gray = gray

        # Vertical chest movement
        vertical_motion = np.median(
            flow[:, :, 1]
        )

        # Smooth movement
        self.motion = (
            0.85 * self.motion
            + 0.15 * vertical_motion
        )

        # Normalize estimated movement
        target = np.clip(
            self.motion * 2.5,
            -1.0,
            1.0
        )

        self.breath_level = (
            0.9 * self.breath_level
            + 0.1 * target
        )

        return self.breath_level

    def reset(self):
        self.previous_gray = None
        self.motion = 0.0
        self.breath_level = 0.0