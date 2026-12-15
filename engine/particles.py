# engine/particles.py
import math
import random
from typing import List
from PIL import Image

class PetalParticle:
    def __init__(self, x_range, y_start, petal_img: Image.Image):
        self.x = random.uniform(*x_range)
        self.y = y_start - random.uniform(0, 150)
        self.base_x = self.x
        self.vy = random.uniform(2.0, 4.2)
        self.angle = random.uniform(0, 360)
        self.va = random.uniform(-4.0, 4.0)
        self.drift_freq = random.uniform(1.5, 3.0)
        self.drift_amp = random.uniform(15.0, 35.0)
        self.drift_phase = random.uniform(0, math.pi * 2)
        self.img = petal_img
        self.alpha = random.uniform(0.7, 1.0)
        self.active = True

    def update(self, dt: float, max_y: int):
        self.y += self.vy
        self.angle += self.va
        self.x = self.base_x + math.sin(self.y * 0.02 * self.drift_freq + self.drift_phase) * self.drift_amp
        if self.y > max_y - 20:
            self.alpha -= dt * 1.5
            if self.alpha <= 0:
                self.active = False

class SparkleParticle:
    def __init__(self, cx, cy, radius=50):
        r = random.uniform(0, radius)
        theta = random.uniform(0, math.pi * 2)
        self.x = cx + r * math.cos(theta)
        self.y = cy + r * math.sin(theta)
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = random.uniform(-1.8, -0.4)
        self.size = random.uniform(2.0, 5.0)
        self.life = 1.0
        self.decay = random.uniform(0.5, 1.2)
        self.color = random.choice([
            (255, 235, 120),  # Bright gold
            (255, 255, 200),  # White-gold
            (255, 190, 60),   # Deep amber gold
        ])

    def update(self, dt: float):
        self.x += self.vx
        self.y += self.vy
        self.life -= dt * self.decay
        return self.life > 0

class ParticleManager:
    def __init__(self, petal_images: List[Image.Image]):
        self.petal_images = petal_images
        self.petals: List[PetalParticle] = []
        self.sparkles: List[SparkleParticle] = []
        self.is_showering = False
        self.shower_timer = 0.0

    def trigger_pushparchana(self, x_range, count=30):
        """Trigger a shower of fragrant flower petals"""
        self.is_showering = True
        self.shower_timer = 4.0
        if not self.petal_images:
            return
        for _ in range(count):
            img = random.choice(self.petal_images)
            self.petals.append(PetalParticle(x_range, -20, img))

    def trigger_sparkles(self, cx, cy, count=25):
        """Trigger sacred divine golden radiance sparkles"""
        for _ in range(count):
            self.sparkles.append(SparkleParticle(cx, cy, radius=60))

    def update(self, dt: float, win_h: int):
        if self.is_showering:
            self.shower_timer -= dt
            if self.shower_timer <= 0:
                self.is_showering = False

        # Update petals
        self.petals = [p for p in self.petals if p.active]
        for p in self.petals:
            p.update(dt, win_h)

        # Update sparkles
        self.sparkles = [s for s in self.sparkles if s.update(dt)]

    def has_active_particles(self) -> bool:
        return bool(self.petals or self.sparkles or self.is_showering)
