import cv2
import math
import numpy as np


CYAN = (255, 220, 80)
RED = (35, 55, 220)
GOLD = (0, 190, 255)
WHITE = (255, 255, 255)
DARK = (25, 20, 20)


class ArcaneHUD:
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

    def panel(self, frame, x, y, width, height):
        """Draw a translucent futuristic panel."""

        overlay = frame.copy()

        cv2.rectangle(
            overlay,
            (x, y),
            (x + width, y + height),
            DARK,
            -1
        )

        cv2.addWeighted(
            overlay, 0.65,
            frame, 0.35,
            0, frame
        )

        cv2.rectangle(
            frame,
            (x, y),
            (x + width, y + height),
            RED,
            1,
            cv2.LINE_AA
        )

        # Decorative corner accents
        for px, py, sx, sy in [
            (x, y, 1, 1),
            (x + width, y, -1, 1),
            (x, y + height, 1, -1),
            (x + width, y + height, -1, -1)
        ]:
            cv2.line(
                frame,
                (px, py),
                (px + sx * 16, py),
                GOLD,
                2,
                cv2.LINE_AA
            )

            cv2.line(
                frame,
                (px, py),
                (px, py + sy * 16),
                GOLD,
                2,
                cv2.LINE_AA
            )

    def energy_bar(self, frame, x, y, width, energy):

        progress = min(max(energy / 20.0, 0.0), 1.0)

        cv2.rectangle(
            frame,
            (x, y),
            (x + width, y + 9),
            (65, 55, 45),
            -1
        )

        cv2.rectangle(
            frame,
            (x, y),
            (x + int(width * progress), y + 9),
            CYAN if energy < 10 else GOLD,
            -1
        )

    def reactor_gauge(self, frame, center, now):

        x, y = center

        cv2.circle(
            frame, center, 38,
            CYAN, 2, cv2.LINE_AA
        )

        cv2.circle(
            frame, center, 28,
            GOLD, 1, cv2.LINE_AA
        )

        pulse = 12 + int(2 * math.sin(now * 4))

        cv2.circle(
            frame, center, pulse,
            CYAN, -1, cv2.LINE_AA
        )

        cv2.circle(
            frame, center, 5,
            WHITE, -1, cv2.LINE_AA
        )

        for i in range(12):
            angle = now * 0.25 + i * math.tau / 12

            p1 = (
                int(x + 32 * math.cos(angle)),
                int(y + 32 * math.sin(angle))
            )

            p2 = (
                int(x + 38 * math.cos(angle)),
                int(y + 38 * math.sin(angle))
            )

            cv2.line(
                frame, p1, p2,
                CYAN, 2, cv2.LINE_AA
            )

    def render(self, frame, now, left_energy, right_energy,
            fusion_armed, fps, hands_count=0,
            particle_count=0, combat_intensity=0.0):

        h, w = frame.shape[:2]

        # Calculate facial movement intensity
        intensity = max(0.0, min(1.0, combat_intensity))
        
        # Use the strongest charged cannon
        max_energy = max(left_energy, right_energy)

        # Overdrive requires sustained charging
        charging = max_energy >= 20.0

        if charging:
            intensity = min(1.0, intensity * 1.5)

        # ==================================
        # PROGRESSIVE COMBAT OVERDRIVE
        # ==================================

        # Charging duration determines the power stage
        max_energy = max(left_energy, right_energy)

        # Facial gesture controls the intensity
        face_power = max(
            0.0,
            min(1.0, combat_intensity)
        )

        # Stage 1: Normal charging (0-10 seconds)
        # Stage 2: Warning (10-15 seconds)
        # Stage 3: Critical (15-20 seconds)
        # Stage 4: Full Overdrive (20+ seconds)

        if max_energy >= 10.0:

            # Gradually increase from 10 to 20 seconds
            charge_power = min(
                1.0,
                (max_energy - 10.0) / 10.0
            )

            # Facial gesture amplifies the effect
            power = charge_power * (
                0.35 + 0.65 * face_power
            )

            # Progressive red screen tint
            red_layer = np.zeros_like(frame)
            red_layer[:] = (15, 15, 180)

            tint_strength = min(
                0.35,
                0.05 + power * 0.30
            )

            cv2.addWeighted(
                red_layer,
                tint_strength,
                frame,
                1.0 - tint_strength,
                0,
                frame
            )

            # Pulsating red warning border
            pulse = 0.5 + 0.5 * math.sin(now * 10)

            thickness = max(
                2,
                int(2 + power * 10 * pulse)
            )

            cv2.rectangle(
                frame,
                (0, 0),
                (w - 1, h - 1),
                (20, 20, 255),
                thickness
            )

            # Screen shaking only after 20 seconds
            if max_energy >= 20.0 and face_power > 0.10:

                shake = int(
                    2 + 5 * face_power
                )

                dx = int(math.sin(now * 37) * shake)
                dy = int(math.cos(now * 43) * shake)

                matrix = np.float32([
                    [1, 0, dx],
                    [0, 1, dy]
                ])

                frame[:] = cv2.warpAffine(
                    frame,
                    matrix,
                    (w, h),
                    borderMode=cv2.BORDER_REFLECT
                )

            # Display charging stage
            if max_energy >= 20.0:
                status = "OVERDRIVE ACTIVE"
                color = (30, 50, 255)

            elif max_energy >= 15.0:
                status = "CRITICAL ENERGY"
                color = (0, 100, 255)

            else:
                status = "HIGH ENERGY"
                color = GOLD

            cv2.putText(
                frame,
                status,
                (max(10, w // 2 - 130), h - 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                color,
                2,
                cv2.LINE_AA
            )

        margin = 18

        # ==================================
        # TOP-LEFT: SYSTEM BRANDING
        # ==================================

        self.panel(frame, margin, 18, 200, 55)

        self.text(
            frame, "ARCANEX",
            margin + 15, 47,
            0.8, RED
        )

        self.text(
            frame, "ARMOUR SYSTEM // ONLINE",
            margin + 15, 70,
            0.38, CYAN
        )

        # ==================================
        # LEFT: ENERGY SYSTEM
        # ==================================

        panel_y = 105

        self.panel(frame, margin, panel_y, 200, 185)

        self.text(
            frame, "ENERGY SYSTEM",
            margin + 15, panel_y + 27,
            0.55, GOLD
        )

        self.text(
            frame,
            f"LEFT CANNON  {left_energy:.1f}s",
            margin + 15, panel_y + 62
        )

        self.energy_bar(
            frame,
            margin + 15,
            panel_y + 73,
            170,
            left_energy
        )

        self.text(
            frame,
            f"RIGHT CANNON {right_energy:.1f}s",
            margin + 15, panel_y + 113
        )

        self.energy_bar(
            frame,
            margin + 15,
            panel_y + 124,
            170,
            right_energy
        )

        fusion_text = (
            "FUSION: ARMED"
            if fusion_armed
            else "FUSION: STANDBY"
        )

        self.text(
            frame,
            fusion_text,
            margin + 15,
            panel_y + 165,
            0.45,
            GOLD if fusion_armed else CYAN
        )

        # ==================================
        # TOP-RIGHT: REACTOR
        # ==================================

        right_x = w - 205

        self.panel(frame, right_x, 18, 185, 145)

        self.text(
            frame,
            "POWER CORE",
            right_x + 35, 42,
            0.48, CYAN
        )

        self.reactor_gauge(
            frame,
            (right_x + 92, 100),
            now
        )

        # ==================================
        # BOTTOM-LEFT: PERFORMANCE
        # ==================================

        bottom_y = h - 92

        self.panel(
            frame,
            margin,
            bottom_y,
            220,
            72
        )

        self.text(
            frame,
            f"FPS: {fps:.1f}  HANDS: {hands_count}",
            margin + 15,
            bottom_y + 28,
            0.45,
            WHITE
        )

        self.text(
            frame,
            f"PARTICLES: {particle_count}",
            margin + 15,
            bottom_y + 53,
            0.42,
            CYAN
        )

        # ==================================
        # FUTURISTIC CORNER DETAILS
        # ==================================

        corners = [
            (8, 8, 1, 1),
            (w - 8, 8, -1, 1),
            (8, h - 8, 1, -1),
            (w - 8, h - 8, -1, -1)
        ]

        for x, y, sx, sy in corners:
            cv2.line(
                frame,
                (x, y),
                (x + sx * 65, y),
                RED, 2, cv2.LINE_AA
            )

            cv2.line(
                frame,
                (x, y),
                (x, y + sy * 65),
                RED, 2, cv2.LINE_AA
            )

        return frame