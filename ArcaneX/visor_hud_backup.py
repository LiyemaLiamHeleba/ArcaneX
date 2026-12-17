import cv2
import math
import numpy as np


CYAN = (255, 220, 80)
BLUE = (255, 130, 35)
WHITE = (255, 255, 255)
GOLD = (0, 190, 255)
RED = (35, 45, 230)


class ArcaneVisor:
    def __init__(self):
        self.font = cv2.FONT_HERSHEY_SIMPLEX

    def text(self, frame, message, x, y,
             scale=0.5, color=CYAN):
        cv2.putText(
            frame,
            message,
            (int(x), int(y)),
            self.font,
            scale,
            color,
            1,
            cv2.LINE_AA
        )

    def ring(self, frame, center, radius, now, speed=1.0):
        x, y = center

        cv2.circle(
            frame, center, radius,
            CYAN, 1, cv2.LINE_AA
        )

        cv2.circle(
            frame, center, int(radius * 0.75),
            BLUE, 1, cv2.LINE_AA
        )

        for i in range(24):
            angle = now * speed + i * math.tau / 24

            inner = radius * 0.88
            outer = radius

            p1 = (
                int(x + inner * math.cos(angle)),
                int(y + inner * math.sin(angle))
            )

            p2 = (
                int(x + outer * math.cos(angle)),
                int(y + outer * math.sin(angle))
            )

            cv2.line(
                frame, p1, p2,
                CYAN, 1, cv2.LINE_AA
            )

    def render(self, frame, now, left_energy, right_energy,
               fusion_armed, fps, combat_intensity=0.0):

        h, w = frame.shape[:2]

        # Darken camera feed for visor appearance
        frame = cv2.convertScaleAbs(
            frame,
            alpha=0.35,
            beta=0
        )

        # Cool blue visor tint
        tint = np.zeros_like(frame)
        tint[:] = (45, 15, 5)

        frame = cv2.addWeighted(
            frame, 0.85,
            tint, 0.15,
            0
        )

        # Central targeting system
        center = (w // 2, h // 2)
        radius = max(35, int(min(w, h) * 0.20))

        self.ring(
            frame,
            center,
            radius,
            now,
            speed=0.5
        )

        self.ring(
            frame,
            center,
            int(radius * 0.65),
            now,
            speed=-0.8
        )

        # Targeting crosshair
        cv2.line(
            frame,
            (center[0] - 15, center[1]),
            (center[0] + 15, center[1]),
            WHITE, 1, cv2.LINE_AA
        )

        cv2.line(
            frame,
            (center[0], center[1] - 15),
            (center[0], center[1] + 15),
            WHITE, 1, cv2.LINE_AA
        )

        # System information
        self.text(frame, "ARCANEX // INTERNAL VISOR",
                  25, 35, 0.65)

        self.text(
            frame,
            f"LEFT CANNON: {left_energy:.1f}s",
            25, 75
        )

        self.text(
            frame,
            f"RIGHT CANNON: {right_energy:.1f}s",
            25, 105
        )

        fusion_text = (
            "FUSION SYSTEM: ARMED"
            if fusion_armed
            else "FUSION SYSTEM: STANDBY"
        )

        self.text(
            frame,
            fusion_text,
            25, 145,
            0.45,
            GOLD if fusion_armed else CYAN
        )

        # Combat intensity
        intensity = max(
            0.0,
            min(1.0, combat_intensity)
        )

        if intensity > 0.15:
            overlay = frame.copy()

            cv2.rectangle(
                overlay,
                (0, 0),
                (w - 1, h - 1),
                RED,
                int(2 + intensity * 12)
            )

            cv2.addWeighted(
                overlay,
                intensity * 0.5,
                frame,
                1.0 - intensity * 0.5,
                0,
                frame
            )

        # Bottom diagnostics
        self.text(
            frame,
            f"FPS {fps:.1f} | VISOR ONLINE",
            25, h - 25,
            0.45,
            WHITE
        )

        return frame