import random

import cv2


class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-260, 260)
        self.vy = random.uniform(-360, -90)
        self.gravity = random.uniform(520, 760)
        self.life = random.uniform(0.35, 0.9)
        self.max_life = self.life
        self.radius = random.randint(3, 8)
        self.color = color

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt

    def draw(self, frame):
        if self.life <= 0:
            return
        alpha = max(0.0, self.life / self.max_life)
        radius = max(1, int(self.radius * alpha))
        cv2.circle(frame, (int(self.x), int(self.y)), radius, self.color, -1)


class Splash:
    def __init__(self, x, y, image, angle=0):
        self.x = x
        self.y = y
        self.image = image
        self.angle = angle
        self.life = 0.45
        self.max_life = self.life
        self.size = random.randint(110, 170)

    def update(self, dt):
        self.life -= dt

    @property
    def alive(self):
        return self.life > 0


class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.splashes = []

    def fruit_burst(self, x, y, color, splash_image=None):
        for _ in range(14):
            self.particles.append(Particle(x, y, color))
        if splash_image is not None:
            self.splashes.append(Splash(x, y, splash_image, random.uniform(-45, 45)))

    def bomb_burst(self, x, y, splash_image=None):
        for _ in range(20):
            self.particles.append(Particle(x, y, random.choice([(0, 80, 255), (0, 180, 255), (40, 40, 40)])))
        if splash_image is not None:
            self.splashes.append(Splash(x, y, splash_image, random.uniform(0, 360)))

    def update(self, dt):
        for particle in self.particles:
            particle.update(dt)
        for splash in self.splashes:
            splash.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]
        self.splashes = [s for s in self.splashes if s.alive]

    def draw(self, frame, sprite_loader):
        for splash in self.splashes:
            alpha = max(0.0, splash.life / splash.max_life)
            sprite_loader.draw(
                frame,
                splash.image,
                (splash.x, splash.y),
                (splash.size, splash.size),
                splash.angle,
                alpha,
            )
        for particle in self.particles:
            particle.draw(frame)
