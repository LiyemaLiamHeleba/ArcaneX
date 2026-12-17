import cv2
import numpy as np

class Calibration:
    def __init__(self):
        self.background = None
        self.hsv_sample = None

    def capture_background(self, frame):
        self.background = frame.copy()

    def sample_colour(self, frame):
        h, w = frame.shape[:2]
        x, y = w // 2, h // 2
        patch = frame[max(0,y-12):y+12, max(0,x-12):x+12]
        hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
        self.hsv_sample = np.median(hsv.reshape(-1, 3), axis=0).astype(np.uint8)

    @staticmethod
    def draw_target(frame):
        h, w = frame.shape[:2]
        cv2.rectangle(frame, (w//2-12,h//2-12), (w//2+12,h//2+12), (0,255,255), 2)
