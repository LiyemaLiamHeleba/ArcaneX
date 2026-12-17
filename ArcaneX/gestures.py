import math
import time


def dist(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1])

class DualHandGesture:
    def __init__(self):
        self.last_fire = -1e9
        self.ready = False

    def update(self, hands, now):
        if len(hands) < 2:
            self.ready = False
            return False
        separation = dist(hands[0]['palm'], hands[1]['palm'])
        scale = (dist(hands[0]['points'][0], hands[0]['points'][9]) +
                 dist(hands[1]['points'][0], hands[1]['points'][9])) / 2
        # Bring palms close, then pull apart: triggers a fusion burst.
        if separation < 2.5 * scale:
            self.ready = True
        if self.ready and separation > 4.0 * scale and now - self.last_fire > 2.0:
            self.ready = False
            self.last_fire = now
            return True
        return False
    
class FistChargeDetector:
    """Detects fist charging and releases energy when the hand opens."""

    def __init__(self):
        self.charging = False
        self.charge_start = None
        self.charge_level = 0.0
        self.closed_frames = 0
        self.open_frames = 0

    def update(self, points, now=None):
        now = time.monotonic() if now is None else now

        # Calculate hand size
        scale = max(dist(points[0], points[9]), 12.0)

        # Check four fingers against their knuckles
        fingers = [
            (8, 5),    # Index
            (12, 9),   # Middle
            (16, 13),  # Ring
            (20, 17)   # Pinky
        ]

        folded = sum(
            dist(points[tip], points[0]) <
            dist(points[knuckle], points[0]) + 0.35 * scale
            for tip, knuckle in fingers
        )

        # Detect a fully closed fist
        fist_closed = folded == 4

        # Detect an open hand
        hand_open = folded <= 1

        if fist_closed:
            self.closed_frames += 1
            self.open_frames = 0

            if self.closed_frames >= 3 and not self.charging:
                self.charging = True
                self.charge_start = now

        elif hand_open:
            self.open_frames += 1
            self.closed_frames = 0

            if self.charging and self.open_frames >= 3:
                released_energy = self.charge_level

                self.charging = False
                self.charge_start = None
                self.charge_level = 0.0

                return {
                    "charging": False,
                    "released": True,
                    "energy": released_energy
                }

        else:
            self.closed_frames = 0
            self.open_frames = 0

        if self.charging and self.charge_start is not None:
            self.charge_level = now - self.charge_start

        return {
            "charging": self.charging,
            "released": False,
            "energy": self.charge_level
        }


class FusionModeDetector:
    """
    Activates fusion when two charged fists
    are held close together.
    """

    def __init__(self):
        self.armed = False
        self.close_start = None
        self.hold_time = 0.5

    def update(self, hands, charging, now):

        # Both hands must be visible and charging
        if (
            len(hands) < 2
            or not all(charging)
        ):
            if not self.armed:
                self.close_start = None
            return self.armed

        palm1 = hands[0]["palm"]
        palm2 = hands[1]["palm"]

        separation = dist(palm1, palm2)

        # Normalize distance by hand size
        scale1 = dist(
            hands[0]["points"][0],
            hands[0]["points"][9]
        )

        scale2 = dist(
            hands[1]["points"][0],
            hands[1]["points"][9]
        )

        scale = max((scale1 + scale2) / 2, 12.0)

        # Fists must be close together
        if separation < 2.5 * scale:

            if self.close_start is None:
                self.close_start = now

            elif now - self.close_start >= self.hold_time:
                self.armed = True

        else:
            if not self.armed:
                self.close_start = None

        return self.armed

    def reset(self):
        self.armed = False
        self.close_start = None


class PalmVisibilityDetector:
    """Estimate whether the palm is facing the camera."""

    def __init__(self):
        self.visible = False
        self.visible_frames = 0
        self.hidden_frames = 0
        self.openness = 0.0

    def update(self, points_3d, points, label):

        wrist = points_3d[0]
        index = points_3d[5]
        pinky = points_3d[17]

        # Vectors across the palm
        v1 = (
            index[0] - wrist[0],
            index[1] - wrist[1],
            index[2] - wrist[2]
        )

        v2 = (
            pinky[0] - wrist[0],
            pinky[1] - wrist[1],
            pinky[2] - wrist[2]
        )

        # Cross product: palm normal
        normal_z = (
            v1[0] * v2[1]
            - v1[1] * v2[0]
        )

        # MediaPipe handedness depends on image mirroring.
        # This sign may need calibration for your camera.
        palm_facing = (
            normal_z > 0
            if label == "Right"
            else normal_z < 0
        )

        # Check whether fingers are extended
        scale = max(dist(points[0], points[9]), 12.0)

        fingers = [
            (8, 5),
            (12, 9),
            (16, 13),
            (20, 17)
        ]

        folded = sum(
            dist(points[tip], points[0])
            < dist(points[knuckle], points[0]) + 0.35 * scale
            for tip, knuckle in fingers
        )

        # Measure finger extension continuously
        finger_joints = [
            (5, 6, 8),      # Index
            (9, 10, 12),    # Middle
            (13, 14, 16),   # Ring
            (17, 18, 20)    # Pinky
        ]

        def finger_openness(mcp, pip, tip):
            a = (
                points[mcp][0] - points[pip][0],
                points[mcp][1] - points[pip][1]
            )
            b = (
                points[tip][0] - points[pip][0],
                points[tip][1] - points[pip][1]
            )

            dot = a[0] * b[0] + a[1] * b[1]

            magnitude = max(
                math.hypot(*a) * math.hypot(*b),
                1e-6
            )

            angle = math.degrees(
                math.acos(
                    max(-1.0, min(1.0, dot / magnitude))
                )
            )

            # Bent finger approaches 0, straight finger approaches 1
            return max(
                0.0,
                min(1.0, (angle - 70.0) / 100.0)
            )

        openness = sum(
            finger_openness(*joints)
            for joints in finger_joints
        ) / 4.0

        self.openness = openness

        # Orientation still determines whether the palm side is visible
        should_show = palm_facing and openness > 0.05

        # Smooth visibility changes
        if should_show:
            self.visible_frames += 1
            self.hidden_frames = 0

            if self.visible_frames >= 2:
                self.visible = True

        else:
            self.hidden_frames += 1
            self.visible_frames = 0

            if self.hidden_frames >= 2:
                self.visible = False

        return self.visible