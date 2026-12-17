import cv2
import math
import random
import numpy as np

ORANGE = (0, 135, 255)
GOLD = (0, 220, 255)

class MagicCircle:
    def __init__(self):
        self.center = None
        self.openness = 0.0
        self.energy = 0.0
        self.opacity = 0.0
        self.last_seen = -1e9

    def update(self, palm, now, dt):
        if palm is not None:
            self.last_seen = now

            if self.center is None:
                self.center = palm
            else:
                a = 1 - math.exp(-12 * dt)

                self.center = tuple(
                    old + a * (new - old)
                    for old, new in zip(self.center, palm)
                )

        target = 1.0 if now - self.last_seen < 0.3 else 0.0

        self.opacity += (
            target - self.opacity
        ) * (1 - math.exp(-8 * dt))

    def set_energy(self, energy):
        self.energy = max(0.0, energy)

    def set_openness(self, openness):
        self.openness = max(0.0, min(1.0, openness))
    
    def draw(self, layer, now):
        if self.center is None or self.opacity < 0.02:
            return

        x, y = map(int, self.center)

        # OpenCV uses BGR colours
        cyan = (255, 220, 80)
        white = (255, 255, 255)
        dark_blue = (100, 60, 15)

        # Charging duration controls visual intensity
        intensity = min(self.energy / 10.0, 3.0)

        # Energy core grows as you charge
        radius = int(
            (18 + intensity * 7) * self.openness
        )

        if radius < 2:
            return

        # Faster pulsation at higher energy
        pulse_speed = 4 + intensity * 3

        pulse = 1 + (
            0.06 + intensity * 0.03
        ) * math.sin(now * pulse_speed)

        r = int(radius * pulse)

        def fade(color):
            return tuple(
                int(v * self.opacity)
                for v in color
            )

        # Dark mechanical housing
        cv2.circle(
            layer,
            (x, y),
            r + max(1, int(5 * self.openness)),
            fade(dark_blue),
            3,
            cv2.LINE_AA
        )

        # Cyan energy ring
        cv2.circle(
            layer,
            (x, y),
            r,
            fade(cyan),
            2,
            cv2.LINE_AA
        )

        # Growing cyan energy core
        core_radius = max(
            1,
            int((7 + intensity * 4) * self.openness)
        )


        cv2.circle(
            layer,
            (x, y),
            core_radius,
            fade(cyan),
            -1,
            cv2.LINE_AA
        )

        # Bright central energy
        cv2.circle(
            layer,
            (x, y),
            max(3, core_radius // 2),
            fade(white),
            -1,
            cv2.LINE_AA
        )

        # Subtle rotating mechanical details
        for i in range(4):
            angle = now * 0.8 + i * math.tau / 4

            detail_inner = r + 4 * self.openness
            detail_outer = r + 9 * self.openness

            x1 = int(x + detail_inner * math.cos(angle))
            y1 = int(y + detail_inner * math.sin(angle))

            x2 = int(x + detail_outer * math.cos(angle))
            y2 = int(y + detail_outer * math.sin(angle))

            cv2.line(
                layer,
                (x1, y1),
                (x2, y2),
                fade(cyan),
                2,
                cv2.LINE_AA
            )

class Particle:
    def __init__(self, pos, velocity, born, lifetime, radius):
        self.x,self.y = pos
        self.vx,self.vy = velocity
        self.born,self.lifetime,self.radius = born,lifetime,radius

class SpellEffects:
    def __init__(self):
        self.circles = [MagicCircle(),MagicCircle()]
        self.particles = []
        self.shockwaves = []
        self.plasma_blasts = []
        self.overdrive_flash_until = -1e9
        self.burst_until = -1e9
        self.burst_center = (0,0)
        self.rng = random.Random(17)
        

    def fire(self, palm, now):
        """Launch a fiery burst when snapping fingers."""

        if palm is None:
            return

        x, y = palm

        # Bright fireball particles
        for _ in range(100):
            angle = self.rng.uniform(0, math.tau)

            speed = self.rng.uniform(100, 350)

            velocity = (
                math.cos(angle) * speed,
                math.sin(angle) * speed - 50
            )

            self.particles.append(
                Particle(
                    (x, y),
                    velocity,
                    now,
                    self.rng.uniform(0.4, 1.0),
                    self.rng.randint(3, 8)
                )
            )

        self.particles = self.particles[-800:]

        # Golden shockwave
        self.burst_center = palm
        self.burst_until = now + 0.55

    
    def charge(self, palm, energy, now):
        """Generate cyan electrical energy around a charging fist."""

        if palm is None or energy < 2.0:
            return

        x, y = palm

        # Power increases with charging duration
        intensity = min((energy - 2.0) / 8.0, 3.0)

        # Limit particles to protect FPS
        particle_count = int(2 + intensity * 3)

        for _ in range(particle_count):
            angle = self.rng.uniform(0, math.tau)

            radius = 15 + intensity * 12

            px = x + math.cos(angle) * radius
            py = y + math.sin(angle) * radius

            speed = self.rng.uniform(30, 100)

            velocity = (
                math.cos(angle) * speed,
                math.sin(angle) * speed
            )

            self.particles.append(
                Particle(
                    (px, py),
                    velocity,
                    now,
                    self.rng.uniform(0.15, 0.4),
                    self.rng.randint(2, 4)
                )
            )

        self.particles = self.particles[-400:]

    def release_power(self, palm, energy, now):
        """Fire a concentrated cyan-white plasma cannon."""

        if palm is None or energy < 2.0:
            return

        x, y = palm

        # More charging produces a stronger blast
        intensity = min(1.0 + energy / 3.0, 10.0)

        # Activate Overdrive release after 20 seconds
        overdrive = energy >= 20.0

        if overdrive:
            intensity = min(intensity * 1.4, 14.0)
            self.overdrive_flash_until = now + 0.25

        # Store the animated plasma blast
        self.plasma_blasts.append({
            "center": (x, y),
            "start": now,
            "duration": 0.85 if overdrive else 0.45,
            "intensity": intensity
        })

        # Cyan electrical sparks
        particle_count = min(
            int(20 + intensity * 15),
            120
        )

        for _ in range(particle_count):
            angle = self.rng.uniform(0, math.tau)
            speed = self.rng.uniform(100, 300)

            velocity = (
                math.cos(angle) * speed,
                math.sin(angle) * speed
            )

            self.particles.append(
                Particle(
                    (x, y),
                    velocity,
                    now,
                    self.rng.uniform(0.15, 0.45),
                    self.rng.randint(2, 4)
                )
            )

        self.particles = self.particles[-400:]
  
    
    def fusion(self, center, now, energy=5.0):
        """Release combined energy from both hands."""

        if center is None:
            return

        x, y = center

        # More combined charging = stronger fusion
        intensity = min(1.0 + energy / 3.0, 12.0)

        # Create a massive cyan plasma explosion
        self.plasma_blasts.append({
            "center": (x, y),
            "start": now,
            "duration": 0.9,
            "intensity": intensity
        })

        # Electrical particles
        particle_count = min(
            int(40 + intensity * 20),
            250
        )

        for _ in range(particle_count):
            angle = self.rng.uniform(0, math.tau)

            speed = self.rng.uniform(
                150,
                300 + intensity * 60
            )

            velocity = (
                math.cos(angle) * speed,
                math.sin(angle) * speed
            )

            self.particles.append(
                Particle(
                    (x, y),
                    velocity,
                    now,
                    self.rng.uniform(0.4, 1.0),
                    self.rng.randint(3, 7)
                )
            )

        self.particles = self.particles[-500:]

    def render(self, frame, now):
        layer=np.zeros_like(frame)
        for circle in self.circles:
            circle.draw(layer,now)
        alive=[]
        for p in self.particles:
            age=now-p.born
            if age >= p.lifetime:
                continue
            alive.append(p)
            x=int(p.x+p.vx*age)
            y=int(p.y+p.vy*age+35*age*age)
            strength=max(0.0,1-age/p.lifetime)
            # Cyan-blue electrical particles
            color = tuple(
                int(v * strength)
                for v in (255, 220, 80)
            )
            cv2.circle(layer,(x,y),max(1,int(p.radius*strength)),color,-1,cv2.LINE_AA)

        self.particles=alive
        
        active_shockwaves = []

        self.shockwaves = active_shockwaves

        # Plasma cannon animation
        active_blasts = []

        for blast in self.plasma_blasts:
            age = now - blast["start"]
            duration = blast["duration"]

            if age >= duration:
                continue

            active_blasts.append(blast)

            progress = max(0.0, min(1.0, age / duration))
            intensity = blast["intensity"]

            x, y = map(int, blast["center"])

            # Expanding plasma energy
            radius = int(
                12 + progress * (40 + intensity * 20)
            )

            brightness = 1.0 - progress

            cyan = (
                int(255 * brightness),
                int(220 * brightness),
                int(80 * brightness)
            )

            white = (
                int(255 * brightness),
                int(255 * brightness),
                int(255 * brightness)
            )

            # Cyan plasma core
            cv2.circle(
                layer,
                (x, y),
                radius,
                cyan,
                -1,
                cv2.LINE_AA
            )

            # Bright white centre
            cv2.circle(
                layer,
                (x, y),
                max(2, int(radius * 0.45)),
                white,
                -1,
                cv2.LINE_AA
            )

        self.plasma_blasts = active_blasts

        glow=cv2.GaussianBlur(layer,(0,0),9)
        frame=cv2.addWeighted(frame,1.0,glow,.8,0)
        frame=cv2.addWeighted(frame,1.0,layer,1.0,0)

        # Brief red flash for Overdrive release
        if now < self.overdrive_flash_until:
            remaining = self.overdrive_flash_until - now

            strength = min(0.22, remaining * 0.8)

            red_overlay = np.zeros_like(frame)
            red_overlay[:] = (20, 20, 200)

            frame = cv2.addWeighted(
                frame,
                1.0 - strength,
                red_overlay,
                strength,
                0
            )

        return frame