import cv2
import math
import numpy as np
import mediapipe as mp
from collections import deque
from breathing_detector import BreathingDetector

RED = (25, 35, 230)
GOLD = (0, 190, 255)
CYAN = (255, 230, 70)
WHITE = (255, 255, 255)


class ArcaneSuit:
    def __init__(self):
        self.mp_pose = mp.solutions.pose

        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=0,
            smooth_landmarks=True,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        self.mp_face = mp.solutions.face_mesh
        self.face = self.mp_face.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=False,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        self.breath_detector = BreathingDetector()

        # Breathing detection
        self.breath_history = deque(maxlen=30)
        self.breath_baseline = None
        self.breath_level = 0.0
        # Combat intensity tracking
        self.combat_intensity = 0.0
        self.brow_value = 0.0
        self.eye_value = 0.0

    def glow_line(self, layer, a, b, color, thickness=2):
        a = tuple(map(int, a))
        b = tuple(map(int, b))

        cv2.line(layer, a, b, color, thickness + 5, cv2.LINE_AA)
        cv2.line(layer, a, b, WHITE, 1, cv2.LINE_AA)

    def glow_circle(self, layer, center, radius, color):
        center = tuple(map(int, center))
        cv2.circle(layer, center, max(1, int(radius)),
                   color, 3, cv2.LINE_AA)
        cv2.circle(layer, center, 4, WHITE, -1, cv2.LINE_AA)

    def update_breathing(self, landmarks):
        """Estimate breathing using relative torso movement."""

        points = landmarks.landmark

        left_shoulder = points[11]
        right_shoulder = points[12]
        left_hip = points[23]
        right_hip = points[24]

        if min(
            left_shoulder.visibility,
            right_shoulder.visibility,
            left_hip.visibility,
            right_hip.visibility
        ) < 0.6:
            return self.breath_level

        shoulder_y = (
            left_shoulder.y + right_shoulder.y
        ) / 2

        hip_y = (
            left_hip.y + right_hip.y
        ) / 2

        shoulder_width = math.hypot(
            left_shoulder.x - right_shoulder.x,
            left_shoulder.y - right_shoulder.y
        )

        if shoulder_width < 0.01:
            return self.breath_level

        torso_measure = (
            hip_y - shoulder_y
        ) / shoulder_width

        self.breath_history.append(torso_measure)

        if self.breath_baseline is None:
            self.breath_baseline = torso_measure

        self.breath_baseline = (
            0.995 * self.breath_baseline
            + 0.005 * torso_measure
        )

        difference = torso_measure - self.breath_baseline

        target = max(
            -1.0,
            min(1.0, difference * 8)
        )

        self.breath_level = (
            0.85 * self.breath_level
            + 0.15 * target
        )

        return self.breath_level
    
    def draw_body(self, layer, landmarks, w, h, now):
        points = [
            (int(p.x * w), int(p.y * h))
            for p in landmarks.landmark
        ]

        visibility = [
            p.visibility for p in landmarks.landmark
        ]

        def line(a, b, color=RED, thickness=3):
            if visibility[a] > 0.5 and visibility[b] > 0.5:
                self.glow_line(
                    layer, points[a], points[b],
                    color, thickness
                )

        # Mechanical shoulder armour
        for shoulder_id in [11, 12]:
            if visibility[shoulder_id] < 0.5:
                continue

            x, y = points[shoulder_id]

            shoulder_plate = np.array([
                (x - 22, y - 12),
                (x + 22, y - 12),
                (x + 28, y + 5),
                (x + 15, y + 20),
                (x - 15, y + 20),
                (x - 28, y + 5)
            ], dtype=np.int32)

            cv2.fillPoly(
                layer,
                [shoulder_plate],
                (25, 35, 120)
            )

            cv2.polylines(
                layer,
                [shoulder_plate],
                True,
                GOLD,
                2,
                cv2.LINE_AA
            )
        
        # Arms
        # Segmented mechanical arm armour
        armour_red = (30, 40, 155)
        armour_gold = (20, 150, 215)
        dark_metal = (20, 20, 35)

        def draw_arm_segment(start, end, width):
            ax, ay = start
            bx, by = end

            dx = bx - ax
            dy = by - ay

            length = math.hypot(dx, dy)

            if length < 5:
                return

        # Perpendicular direction
            nx = -dy / length
            ny = dx / length

        # Shorten the armour near joints
            padding = min(10, length * 0.12)

            ux = dx / length
            uy = dy / length

            ax += ux * padding
            ay += uy * padding

            bx -= ux * padding
            by -= uy * padding

        # Angular armour panel
            panel = np.array([
                (ax + nx * width, ay + ny * width),
                (bx + nx * width * 0.8, by + ny * width * 0.8),
                (bx - nx * width * 0.8, by - ny * width * 0.8),
                (ax - nx * width, ay - ny * width)
            ], dtype=np.int32)

            cv2.fillPoly(layer, [panel], armour_red)

            cv2.polylines(
                layer,
                [panel],
                True,
                armour_gold,
                2,
                cv2.LINE_AA
            )

        # Mechanical centre detail
            cv2.line(
                layer,
                tuple(map(int, (ax, ay))),
                tuple(map(int, (bx, by))),
                dark_metal,
                2,
                cv2.LINE_AA
            )

        # Left and right arms
        for shoulder, elbow, wrist in [
            (11, 13, 15),
            (12, 14, 16)
        ]:
            if not all(
                visibility[i] > 0.5
                for i in (shoulder, elbow, wrist)
            ):
                continue

            shoulder_point = points[shoulder]
            elbow_point = points[elbow]
            wrist_point = points[wrist]

            upper_length = math.dist(
                shoulder_point,
                elbow_point
            )

            # Scale armour with arm size
            upper_width = max(8, int(upper_length * 0.13))

            draw_arm_segment(
                shoulder_point,
                elbow_point,
                upper_width
            )

            draw_arm_segment(
                elbow_point,
                wrist_point,
                upper_width * 0.8
            )

            # Mechanical elbow joint
            cv2.circle(
                layer,
                elbow_point,
                max(5, int(upper_width * 0.6)),
                dark_metal,
                -1,
                cv2.LINE_AA
            )

            cv2.circle(
                layer,
                elbow_point,
                max(5, int(upper_width * 0.6)),
                armour_gold,
                2,
                cv2.LINE_AA
            )

        # Torso armour
        for a, b in [
            (11, 23), (12, 24),
            (23, 24)
        ]:
            line(a, b, GOLD, 3)

        # Legs
        for a, b in [
            (23, 25), (25, 27),
            (24, 26), (26, 28)
        ]:
            line(a, b, RED, 4)

        # Glowing joints
        for i in [11, 12, 13, 14, 15, 16, 23, 24]:
            if visibility[i] > 0.5:
                self.glow_circle(layer, points[i], 7, GOLD)

        # Chest reactor
        if visibility[11] > 0.5 and visibility[12] > 0.5:
            left = points[11]
            right = points[12]

            center = (
                (left[0] + right[0]) // 2,
                (left[1] + right[1]) // 2 + 45
            )

            shoulder_width = math.dist(left, right)
            radius = max(8, int(shoulder_width * 0.065))
            #

            # Simulated mechanical heartbeat
            heartbeat = now % 1.2

            beat1 = math.exp(-((heartbeat - 0.15) / 0.07) ** 2)
            beat2 = math.exp(-((heartbeat - 0.38) / 0.09) ** 2)

            heart_pulse = beat1 + 0.65 * beat2

            # React to estimated chest movement
            breathing = 0.12 * self.breath_level

            # Combine heartbeat and breathing
            pulse = 1 + breathing + 0.15 * heart_pulse

            #
            cv2.circle(
                layer, center,
                int(radius * pulse),
                CYAN, -1, cv2.LINE_AA
            )

            cv2.circle(
                layer, center,
                int(radius * 1.5),
                GOLD, 3, cv2.LINE_AA
            )

            cv2.circle(
                layer, center,
                max(2, int(radius * 0.45)),
                WHITE, -1, cv2.LINE_AA
            )

    def update_combat_intensity(self, landmarks):
        """
        Estimate deliberate facial tension from eyebrow
        and eye movements. Not an emotion detector.
        """

        pts = landmarks.landmark

        def distance(a, b):
            return math.hypot(
                pts[a].x - pts[b].x,
                pts[a].y - pts[b].y
            )

        # Normalize using eye separation
        face_scale = max(distance(33, 263), 0.01)

        # Eyebrow-to-eye distances
        left_brow = distance(105, 159) / face_scale
        right_brow = distance(334, 386) / face_scale

        brow_distance = (left_brow + right_brow) / 2

        # Eye openness
        left_eye = distance(159, 145) / face_scale
        right_eye = distance(386, 374) / face_scale

        eye_openness = (left_eye + right_eye) / 2

        self.brow_value = brow_distance
        self.eye_value = eye_openness

        # Preserve the current intensity calculation for now
# Calibrated facial gesture sensitivity

# Lower eyebrows increase intensity
        brow_signal = max(
            0.0,
            min(1.0, (0.27 - brow_distance) / 0.09)
        )

        # Narrower eyes increase intensity
        eye_signal = max(
            0.0,
            min(1.0, (0.13 - eye_openness) / 0.04)
        )

        target = (
            0.6 * brow_signal
            + 0.4 * eye_signal
        )

        # Smooth changes to avoid flickering
        self.combat_intensity = (
            0.85 * self.combat_intensity
            + 0.15 * target
        )

        return self.combat_intensity
    
    def draw_helmet(self, layer, landmarks, w, h):
        pts = [
            (int(p.x * w), int(p.y * h))
            for p in landmarks.landmark
        ]

        # Face outline from MediaPipe Face Mesh
        edges = self.mp_face.FACEMESH_FACE_OVAL

        for a, b in edges:
            self.glow_line(
                layer, pts[a], pts[b], GOLD, 2
            )

        # Helmet eye regions
        left_eye = pts[33]
        left_inner = pts[133]

        right_eye = pts[362]
        right_inner = pts[263]

        self.glow_line(
            layer, left_eye, left_inner, CYAN, 5
        )

        self.glow_line(
            layer, right_eye, right_inner, CYAN, 5
        )

        # Helmet forehead pattern
        forehead = pts[10]
        nose = pts[1]

        self.glow_line(
            layer, forehead, nose, RED, 2
        )

        # Jaw armour
        chin = pts[152]
        left_jaw = pts[234]
        right_jaw = pts[454]

        self.glow_line(
            layer, left_jaw, chin, GOLD, 3
        )

        self.glow_line(
            layer, right_jaw, chin, GOLD, 3
        )

    def draw_neck_armour(self, layer, face_landmarks, pose_landmarks, w, h):
        #"""Connect the helmet to the shoulders with mechanical armour."""

        face = face_landmarks.landmark
        pose = pose_landmarks.landmark

        if pose[11].visibility < 0.5 or pose[12].visibility < 0.5:
            return

        def face_point(i):
            return (
                int(face[i].x * w),
                int(face[i].y * h)
            )

        def body_point(i):
            return (
                int(pose[i].x * w),
                int(pose[i].y * h)
            )

        left_jaw = face_point(234)
        right_jaw = face_point(454)
        chin = face_point(152)

        left_shoulder = body_point(11)
        right_shoulder = body_point(12)

        # Neck attachment points, slightly inward from shoulders
        left_neck = (
            int(left_shoulder[0] * 0.65 + right_shoulder[0] * 0.35),
            int(left_shoulder[1] * 0.65 + chin[1] * 0.35)
        )

        right_neck = (
            int(right_shoulder[0] * 0.65 + left_shoulder[0] * 0.35),
            int(right_shoulder[1] * 0.65 + chin[1] * 0.35)
        )

        # Dark mechanical understructure
        for jaw, neck in [
            (left_jaw, left_neck),
            (right_jaw, right_neck)
        ]:
            cv2.line(
                layer, jaw, neck,
                (20, 20, 75), 7, cv2.LINE_AA
            )

        # Thin metallic-red connector
            cv2.line(
                layer, jaw, neck,
                (35, 55, 190), 3, cv2.LINE_AA
            )

        # Gold mechanical joints
            cv2.circle(
                layer, neck, 5,
                (0, 175, 230), -1, cv2.LINE_AA
            )

        # Central collar under the chin
        cv2.line(
            layer,
            left_neck,
            right_neck,
            (0, 150, 210),
            2,
            cv2.LINE_AA
        )

        # Subtle central neck light
        collar_center = (
            (left_neck[0] + right_neck[0]) // 2,
            (left_neck[1] + right_neck[1]) // 2
        )

        cv2.line(
            layer,
            chin,
            collar_center,
            (255, 180, 65),
            2,
            cv2.LINE_AA
        )
    
    
    def draw_hand_armour(self, frame, hand):
        """Draw palm-side and back-of-hand mechanical armour."""

        if hand is None:
            return

        points = hand["points"]

        RED_ARMOUR = (30, 40, 145)
        GOLD_TRIM = (20, 150, 215)
        DARK_METAL = (20, 20, 35)

        def p(index):
            return tuple(map(int, points[index]))

        wrist = p(0)
        index_base = p(5)
        middle_base = p(9)
        ring_base = p(13)
        pinky_base = p(17)

        # Estimate which side of the hand faces the camera
        label = hand["label"]

        cross = (
            (index_base[0] - wrist[0]) *
            (pinky_base[1] - wrist[1])
            -
            (index_base[1] - wrist[1]) *
            (pinky_base[0] - wrist[0])
        )

        palm_facing = (
            cross > 0
            if label == "Right"
            else cross < 0
        )

        # ==================================
        # BACK-OF-HAND ARMOUR
        # ==================================

        if not palm_facing:

            plate = np.array([
                wrist,
                index_base,
                middle_base,
                ring_base,
                pinky_base
            ], dtype=np.int32)

            cv2.fillPoly(
                frame,
                [plate],
                RED_ARMOUR
            )

            cv2.polylines(
                frame,
                [plate],
                True,
                GOLD_TRIM,
                2,
                cv2.LINE_AA
            )

            # Central mechanical panel
            cv2.line(
                frame,
                wrist,
                middle_base,
                GOLD_TRIM,
                2,
                cv2.LINE_AA
            )

            # Side detailing
            cv2.line(
                frame,
                wrist,
                index_base,
                DARK_METAL,
                3,
                cv2.LINE_AA
            )

            cv2.line(
                frame,
                wrist,
                pinky_base,
                DARK_METAL,
                3,
                cv2.LINE_AA
            )

        # ==================================
        # FINGER ARMOUR
        # ==================================

        fingers = [
            [1, 2, 3, 4],
            [5, 6, 7, 8],
            [9, 10, 11, 12],
            [13, 14, 15, 16],
            [17, 18, 19, 20]
        ]

        for finger in fingers:
            for i in range(len(finger) - 1):

                start = p(finger[i])
                end = p(finger[i + 1])

                # Dark joint foundation
                cv2.line(
                    frame,
                    start,
                    end,
                    DARK_METAL,
                    5,
                    cv2.LINE_AA
                )

                # Metallic red armour
                cv2.line(
                    frame,
                    start,
                    end,
                    RED_ARMOUR,
                    3,
                    cv2.LINE_AA
                )

                # Thin gold detailing
                cv2.line(
                    frame,
                    start,
                    end,
                    GOLD_TRIM,
                    1,
                    cv2.LINE_AA
                )

        # Mechanical knuckles
        for index in [5, 9, 13, 17]:

            cv2.circle(
                frame,
                p(index),
                4,
                RED_ARMOUR,
                -1,
                cv2.LINE_AA
            )

            cv2.circle(
                frame,
                p(index),
                4,
                GOLD_TRIM,
                1,
                cv2.LINE_AA
            )
    
    def render(self, frame, now):
        h, w = frame.shape[:2]

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False

        # Detect body and face
        pose_result = self.pose.process(rgb)
        face_result = self.face.process(rgb)

        # Track chest movement using optical flow
        if pose_result.pose_landmarks:
            points = pose_result.pose_landmarks.landmark

            if min(
                points[11].visibility,
                points[12].visibility,
                points[23].visibility,
                points[24].visibility
            ) > 0.5:

                left_shoulder = points[11]
                right_shoulder = points[12]
                left_hip = points[23]
                right_hip = points[24]

                shoulder_x = (
                    left_shoulder.x + right_shoulder.x
                ) / 2

                shoulder_y = (
                    left_shoulder.y + right_shoulder.y
                ) / 2

                hip_y = (
                    left_hip.y + right_hip.y
                ) / 2

                shoulder_width = abs(
                    left_shoulder.x - right_shoulder.x
                )

                chest_region = (
                    (shoulder_x - shoulder_width * 0.3) * w,
                    (shoulder_y + 0.15 * (hip_y - shoulder_y)) * h,
                    (shoulder_x + shoulder_width * 0.3) * w,
                    (shoulder_y + 0.55 * (hip_y - shoulder_y)) * h
                )

                self.breath_level = self.breath_detector.update(
                    frame,
                    chest_region
                )

                print(
                    f"Chest motion: {self.breath_detector.motion:.5f} | "
                    f"Breathing: {self.breath_level:.5f}",
                    end="\r"
                )
       
            else:
                self.breath_detector.reset()
                self.breath_level = 0.0
        else:
            self.breath_detector.reset()
            self.breath_level = 0.0

        # Transparent drawing layer
        layer = np.zeros_like(frame)

        # Detect breathing and draw body armour
        if pose_result.pose_landmarks:

            self.update_breathing(
                pose_result.pose_landmarks
            )           

            self.draw_body(
                layer,
                pose_result.pose_landmarks,
                w,
                h,
                now
            )

        if face_result.multi_face_landmarks:
            face_landmarks = face_result.multi_face_landmarks[0]

            self.update_combat_intensity(face_landmarks)

            self.draw_helmet(
                layer,
                face_landmarks,
                w,
                h
            )
        else:
            self.combat_intensity *= 0.9

        # Apply glow after drawing everything
        glow = cv2.GaussianBlur(
            layer,
            (0, 0),
            8
        )

        frame = cv2.addWeighted(
            frame,
            1.0,
            glow,
            0.30,
            0
        )

        frame = cv2.addWeighted(
            frame,
            1.0,
            layer,
            1.0,
            0
        )

        return frame

    def close(self):
        self.pose.close()
        self.face.close()
