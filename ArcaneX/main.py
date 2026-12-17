import argparse
import math
import time

import cv2

from camera import ThreadedCamera
from tracking import TwoHandTracker
from gestures import (
    FistChargeDetector,
    FusionModeDetector,
    PalmVisibilityDetector
)
from effects import SpellEffects
from suit_overlay import ArcaneSuit
from hud import ArcaneHUD
from visor_hud_backup import ArcaneVisor


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--fullscreen", action="store_true")
    parser.add_argument("--camera", type=int, default=0)

    args = parser.parse_args()

    camera = ThreadedCamera(index=args.camera)
    tracker = TwoHandTracker()
    effects = SpellEffects()
    suit = ArcaneSuit()
    hud = ArcaneHUD()
    visor = ArcaneVisor()
    view_mode = "external"

    # Independent hand charging
    charges = [
        FistChargeDetector(),
        FistChargeDetector()
    ]

    palm_detectors = [
    PalmVisibilityDetector(),
    PalmVisibilityDetector()
]

    # Dedicated Ultimate Fusion detector
    fusion_detector = FusionModeDetector()

    # Store releases only during Fusion Mode
    fusion_releases = [None, None]
    fusion_release_start = None
    fusion_timeout = 0.6

    # Hand tracking
    previous_centers = [None, None]
    last_seen = [-1e9, -1e9]

    last = time.monotonic()
    fps = 0.0

    window = "ArcaneX - Armour System"

    cv2.namedWindow(window, cv2.WINDOW_NORMAL)

    fullscreen = args.fullscreen
    debug = args.debug

    if fullscreen:
        cv2.setWindowProperty(
            window,
            cv2.WND_PROP_FULLSCREEN,
            cv2.WINDOW_FULLSCREEN
        )

    try:
        while True:
            frame = camera.read()

            if frame is None:
                time.sleep(0.01)
                continue

            now = time.monotonic()

            dt = max(0.001, min(now - last, 0.2))
            last = now

            fps = 0.9 * fps + 0.1 / dt

            # Detect hands
            hands, result = tracker.locate(frame)

            slots = [None, None]

            # Match hands to previous positions
            if (
                len(hands) == 2
                and all(p is not None for p in previous_centers)
            ):
                direct = (
                    distance(
                        hands[0]["palm"],
                        previous_centers[0]
                    )
                    + distance(
                        hands[1]["palm"],
                        previous_centers[1]
                    )
                )

                swapped = (
                    distance(
                        hands[1]["palm"],
                        previous_centers[0]
                    )
                    + distance(
                        hands[0]["palm"],
                        previous_centers[1]
                    )
                )

                if direct <= swapped:
                    slots = hands
                else:
                    slots = [hands[1], hands[0]]

            else:
                remaining = list(hands)

                for slot in range(2):
                    if (
                        previous_centers[slot] is not None
                        and remaining
                    ):
                        closest = min(
                            remaining,
                            key=lambda hand: distance(
                                hand["palm"],
                                previous_centers[slot]
                            )
                        )

                        if distance(
                            closest["palm"],
                            previous_centers[slot]
                        ) < 180:
                            slots[slot] = closest
                            remaining.remove(closest)

                for slot in range(2):
                    if slots[slot] is None and remaining:
                        slots[slot] = remaining.pop(0)

            # Reset these once per camera frame
            charging_states = [False, False]
            release_events = [None, None]
            energy_levels = [0.0, 0.0]

            # Process each hand independently
            for slot, hand in enumerate(slots):

                palm = hand["palm"] if hand else None

                if hand:

                    # Reset gesture state after losing hand tracking
                    if now - last_seen[slot] > 0.7:
                        charges[slot] = FistChargeDetector()
                        palm_detectors[slot] = PalmVisibilityDetector()


                    last_seen[slot] = now
                    previous_centers[slot] = palm

                    charge = charges[slot].update(
                        hand["points"],
                        now
                    )

                    palm_visible = palm_detectors[slot].update(
                        hand["points_3d"],
                        hand["points"],
                        hand["label"]
                    )

                    effects.circles[slot].set_openness(
                        palm_detectors[slot].openness
                        if palm_visible else 0.0
                    )

                    charging_states[slot] = charge["charging"]
                    energy_levels[slot] = (
                    charge["energy"] if charge["charging"] else 0.0
                    )
                    effects.circles[slot].set_energy(
                    charge["energy"] if charge["charging"] else 0.0
                    )

                    # Charging effects
                    if charge["charging"]:

                        effects.charge(
                            palm,
                            charge["energy"],
                            now
                        )

                        if debug:
                            print(
                                f"Hand {slot + 1} charging: "
                                f"{charge['energy']:.1f}s",
                                end="\r"
                            )

                    # Record a release
                    if charge["released"] and charge["energy"] >= 2.0:

                        release_events[slot] = {
                            "energy": charge["energy"],
                            "palm": palm,
                            "time": now
                        }

                        print(
                            f"\nHand {slot + 1} released "
                            f"{charge['energy']:.1f}s of energy"
                        )

                    elif now - last_seen[slot] > 0.7:
                        previous_centers[slot] = None
                        charges[slot] = FistChargeDetector()
                        palm_detectors[slot] = PalmVisibilityDetector()
                        effects.circles[slot].set_openness(0.0)


                # Update hand-following magic circles
                effects.circles[slot].update(
                    palm if hand else None,
                    now,
                    dt
                )
            # =====================================
            # FUSION ACTIVATION
            # =====================================

            if not fusion_detector.armed:

                fusion_detector.update(
                    slots if all(
                        hand is not None for hand in slots
                    ) else [],
                    charging_states,
                    now
                )

                if fusion_detector.armed:
                    print("\nULTIMATE FUSION ARMED!")

            # =====================================
            # REPULSOR RELEASES
            # =====================================

            if fusion_detector.armed:

                # Preserve release events across frames
                for slot in range(2):

                    event = release_events[slot]

                    if event is not None:

                        fusion_releases[slot] = event

                        if fusion_release_start is None:
                            fusion_release_start = now

                # Both hands released
                if all(
                    event is not None
                    for event in fusion_releases
                ):

                    left = fusion_releases[0]
                    right = fusion_releases[1]

                    center = (
                        (
                            left["palm"][0]
                            + right["palm"][0]
                        ) / 2,
                        (
                            left["palm"][1]
                            + right["palm"][1]
                        ) / 2
                    )

                    total_energy = (
                        left["energy"]
                        + right["energy"]
                    )

                    effects.fusion(
                        center,
                        now,
                        total_energy
                    )

                    print(
                        f"\nULTIMATE FUSION! "
                        f"Combined energy: "
                        f"{total_energy:.1f}s"
                    )

                    fusion_detector.reset()
                    fusion_releases = [None, None]
                    fusion_release_start = None

                # Fusion timeout
                elif (
                    fusion_release_start is not None
                    and now - fusion_release_start
                    >= fusion_timeout
                ):

                    # Fire any hand that released
                    for event in fusion_releases:

                        if event is not None:
                            effects.release_power(
                                event["palm"],
                                event["energy"],
                                now
                            )

                    fusion_detector.reset()
                    fusion_releases = [None, None]
                    fusion_release_start = None

                    print("\nFusion cancelled")

            else:

                # Normal mode: independent repulsors
                for slot, event in enumerate(release_events):

                    if event is not None:

                        effects.release_power(
                            event["palm"],
                            event["energy"],
                            now
                        )

                        print(
                            f"REPULSOR {slot + 1} FIRED!"
                        )

            # =====================================
            # EXTERNAL / INTERNAL VIEW SYSTEM
            # =====================================

            if view_mode == "external":

                # External view: armour and powers
                frame = suit.render(frame, now)

                for hand in slots:
                    if hand is not None:
                        suit.draw_hand_armour(frame, hand)

                frame = effects.render(frame, now)

                # External robotic HUD
                frame = hud.render(
                    frame,
                    now,
                    energy_levels[0],
                    energy_levels[1],
                    fusion_detector.armed,
                    fps,
                    len(hands),
                    len(effects.particles),
                    suit.combat_intensity
                )

            else:

                # Keep tracking active without displaying armour
                camera_frame = frame.copy()

                suit.render(frame, now)

                frame = camera_frame

                # Keep plasma effects active
                frame = effects.render(frame, now)

                # Internal helmet visor
                frame = visor.render(
                    frame,
                    now,
                    energy_levels[0],
                    energy_levels[1],
                    fusion_detector.armed,
                    fps,
                    suit.combat_intensity
                )
            if debug:

                tracker.draw(frame, result)

                cv2.putText(
                    frame,
                    (
                        f"FPS {fps:.1f} | "
                        f"Hands {len(hands)} | "
                        f"Particles {len(effects.particles)}"
                    ),
                    (12, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2
                )

                status = (
                    "FUSION ARMED"
                    if fusion_detector.armed
                    else "REPULSORS READY"
                )

                cv2.putText(
                    frame,
                    status,
                    (12, 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 220, 255),
                    2
                )

            cv2.imshow(window, frame)

            key = cv2.waitKey(1) & 0xFF

            if key in (27, ord("q")):
                break

            if key == ord("d"):
                debug = not debug

            if key == ord("v"):
                view_mode = (
                    "internal"
                    if view_mode == "external"
                    else "external"
                )

                print(f"ArcaneX view: {view_mode.upper()}")    

            if key == ord("f"):

                fullscreen = not fullscreen

                cv2.setWindowProperty(
                    window,
                    cv2.WND_PROP_FULLSCREEN,
                    (
                        cv2.WINDOW_FULLSCREEN
                        if fullscreen
                        else cv2.WINDOW_NORMAL
                    )
                )

    finally:
        suit.close()
        tracker.close()
        camera.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()