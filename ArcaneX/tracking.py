import cv2
import mediapipe as mp

class TwoHandTracker:
    def __init__(self):
        self.api = mp.solutions.hands
        self.detector = self.api.Hands(
            static_image_mode=False,
            max_num_hands=2,
            model_complexity=0,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )
        self.drawer = mp.solutions.drawing_utils

    def locate(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False

        result = self.detector.process(rgb)

        h, w = frame.shape[:2]
        hands = []

        if result.multi_hand_landmarks:
            for index, hand in enumerate(result.multi_hand_landmarks):
                points = [
                    (lm.x * w, lm.y * h)
                    for lm in hand.landmark
                ]

                points_3d = [
                    (lm.x, lm.y, lm.z)
                    for lm in hand.landmark
                ]

                palm_ids = (0, 5, 9, 13, 17)

                palm = (
                    sum(points[i][0] for i in palm_ids) / 5,
                    sum(points[i][1] for i in palm_ids) / 5
                )

                label = (
                    result.multi_handedness[index].classification[0].label
                    if result.multi_handedness
                    else str(index)
                )

                hands.append({
                    "palm": palm,
                    "points": points,
                    "points_3d": points_3d,
                    "label": label
                })

        return hands, result


    def draw(self, frame, result):
        if result.multi_hand_landmarks:
            for hand in result.multi_hand_landmarks:
                self.drawer.draw_landmarks(frame, hand, self.api.HAND_CONNECTIONS)

    def close(self):
        self.detector.close()
