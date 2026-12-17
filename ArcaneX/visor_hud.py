import cv2
import math
import numpy as np


CYAN = (255, 220, 90)
BLUE = (255, 130, 35)
WHITE = (255, 255, 255)
GOLD = (0, 190, 255)
RED = (35, 45, 230)


class ArcaneVisor:

    def __init__(self):
        self.font = cv2.FONT_HERSHEY_SIMPLEX

    def text(self, frame, message, x, y,
             scale=0.45, color=CYAN):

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

    def arc(self, frame, center, radius,
            start, end, color=CYAN, thickness=1):

        cv2.ellipse(
            frame,
            center,
            (radius, radius),
            0,
            start,
            end,
            color,
            thickness,
            cv2.LINE_AA
        )

    def targeting_scanner(self, frame, center, radius, now):

        x, y = center

        # Outer targeting system
        self.arc(frame, center, radius, 15, 155)
        self.arc(frame, center, radius, 195, 345)

        self.arc(
            frame,
            center,
            int(radius * 0.83),
            0,
            360,
            BLUE
        )

        self.arc(
            frame,
            center,
            int(radius * 0.58),
            0,
            360,
            CYAN
        )

        # Rotating scanner segments
        for i in range(32):

            angle = now * 0.45 + i * math.tau / 32

            inner = radius * 0.87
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
                frame,
                p1,
                p2,
                CYAN if i % 4 else WHITE,
                1,
                cv2.LINE_AA
            )

        # Rotating highlighted scanning arc
        angle = math.degrees(now * 0.8) % 360

        self.arc(
            frame,
            center,
            int(radius * 0.72),
            angle,
            angle + 65,
            WHITE,
            3
        )

        # Central targeting marker
        cv2.circle(
            frame,
            center,
            5,
            CYAN,
            1,
            cv2.LINE_AA
        )

        cv2.line(
            frame,
            (x - 14, y),
            (x + 14, y),
            CYAN,
            1,
            cv2.LINE_AA
        )

        cv2.line(
            frame,
            (x, y - 14),
            (x, y + 14),
            CYAN,
            1,
            cv2.LINE_AA
        )

    def energy_gauge(self, frame, x, y, energy, label):

        progress = min(max(energy / 20.0, 0.0), 1.0)

        self.text(
            frame,
            label,
            x,
            y,
            0.42
        )

        cv2.rectangle(
            frame,
            (x, y + 12),
            (x + 130, y + 20),
            (45, 45, 45),
            -1
        )

        cv2.rectangle(
            frame,
            (x, y + 12),
            (x + int(130 * progress), y + 20),
            GOLD if energy >= 10 else CYAN,
            -1
        )

    def render(
        self,
        frame,
        now,
        left_energy,
        right_energy,
        fusion_armed,
        fps,
        combat_intensity=0.0
    ):

        h, w = frame.shape[:2]

        # ==================================
        # CINEMATIC HELMET VIEWPORT
        # ==================================

        frame = cv2.convertScaleAbs(
            frame,
            alpha=0.48,
            beta=0
        )

        # Subtle blue atmospheric tint
        blue_layer = np.zeros_like(frame)
        blue_layer[:] = (45, 15, 5)

        frame = cv2.addWeighted(
            frame,
            0.88,
            blue_layer,
            0.12,
            0
        )

        # Helmet-shaped viewing boundary
        mask = np.zeros((h, w), dtype=np.uint8)

        cv2.ellipse(
            mask,
            (w // 2, h // 2),
            (max(1, int(w * 0.49)),
             max(1, int(h * 0.47))),
            0,
            0,
            360,
            255,
            -1
        )

        # Soft visor edge
        mask = cv2.GaussianBlur(
            mask,
            (21, 21),
            0
        )

        frame = (
            frame.astype(np.float32)
            * (mask[:, :, None] / 255.0)
        ).astype(np.uint8)

        # ==================================
        # HOLOGRAPHIC HELMET FRAME
        # ==================================

        cv2.ellipse(
            frame,
            (w // 2, h // 2),
            (max(1, int(w * 0.48)),
             max(1, int(h * 0.45))),
            0,
            195,
            345,
            BLUE,
            1,
            cv2.LINE_AA
        )

        cv2.ellipse(
            frame,
            (w // 2, h // 2),
            (max(1, int(w * 0.48)),
             max(1, int(h * 0.45))),
            0,
            15,
            165,
            CYAN,
            1,
            cv2.LINE_AA
        )

        # ==================================
        # OFFSET EYE TARGETING SYSTEM
        # ==================================

        scanner_center = (
            int(w * 0.38),
            int(h * 0.47)
        )

        scanner_radius = max(
            20,
            int(min(w, h) * 0.19)
        )

        self.targeting_scanner(
            frame,
            scanner_center,
            scanner_radius,
            now
        )

        # ==================================
        # UPPER SYSTEM TELEMETRY
        # ==================================

        self.text(
            frame,
            "ARCANEX // VISOR ONLINE",
            int(w * 0.07),
            int(h * 0.10),
            0.5
        )

        self.text(
            frame,
            "ARMOUR INTEGRITY: ACTIVE",
            int(w * 0.07),
            int(h * 0.15),
            0.38
        )

        self.text(
            frame,
            "CORE SYSTEMS // NOMINAL",
            int(w * 0.67),
            int(h * 0.10),
            0.38
        )

        # ==================================
        # LEFT-SIDE DIAGNOSTICS
        # ==================================

        self.energy_gauge(
            frame,
            int(w * 0.06),
            int(h * 0.35),
            left_energy,
            "LEFT PLASMA"
        )

        self.energy_gauge(
            frame,
            int(w * 0.06),
            int(h * 0.46),
            right_energy,
            "RIGHT PLASMA"
        )

        # ==================================
        # RIGHT-SIDE SYSTEM MODULES
        # ==================================

        module_x = int(w * 0.78)

        modules = [
            "TARGETING",
            "PLASMA SYSTEM",
            "ARMOUR LINK",
            "FUSION CORE"
        ]

        for i, name in enumerate(modules):

            y = int(h * (0.32 + i * 0.11))

            cv2.circle(
                frame,
                (module_x, y),
                12,
                CYAN,
                1,
                cv2.LINE_AA
            )

            cv2.circle(
                frame,
                (module_x, y),
                4,
                BLUE,
                -1,
                cv2.LINE_AA
            )

            self.text(
                frame,
                name,
                module_x + 20,
                y + 4,
                0.35
            )

        # ==================================
        # FUSION SYSTEM
        # ==================================

        fusion_status = (
            "FUSION CORE // ARMED"
            if fusion_armed
            else "FUSION CORE // STANDBY"
        )

        self.text(
            frame,
            fusion_status,
            int(w * 0.35),
            int(h * 0.88),
            0.43,
            GOLD if fusion_armed else CYAN
        )

        # ==================================
        # COMBAT OVERDRIVE
        # ==================================

        max_energy = max(left_energy, right_energy)

        if max_energy >= 20.0:

            intensity = max(
                0.0,
                min(1.0, combat_intensity)
            )

            overlay = frame.copy()

            cv2.ellipse(
                overlay,
                (w // 2, h // 2),
                (max(1, int(w * 0.48)),
                 max(1, int(h * 0.45))),
                0,
                0,
                360,
                RED,
                4,
                cv2.LINE_AA
            )

            cv2.addWeighted(
                overlay,
                0.3 + 0.3 * intensity,
                frame,
                0.7 - 0.3 * intensity,
                0,
                frame
            )

            self.text(
                frame,
                "OVERDRIVE ACTIVE",
                int(w * 0.40),
                int(h * 0.16),
                0.55,
                RED
            )

        # ==================================
        # LOWER HELMET DIAGNOSTICS
        # ==================================

        self.text(
            frame,
            f"FPS {fps:.1f} // SYSTEM STABLE",
            int(w * 0.07),
            int(h * 0.91),
            0.38,
            WHITE
        )

        return frame