import random


class SlicedFruit:
    """Lightweight fruit halves after a cut."""

    def __init__(self, x, y, base_sprite, radius, direction):
        self.x = x
        self.y = y
        self.sprite = base_sprite
        self.radius = radius
        self.size = radius * 1.9
        self.vx = direction * random.uniform(150, 280)
        self.vy = random.uniform(-180, -80)
        self.gravity = 760
        self.rotation = random.uniform(0, 360)
        self.angular_velocity = direction * random.uniform(260, 440)
        self.life = 1.5
        self.direction = direction

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.rotation += self.angular_velocity * dt
        self.life -= dt

    @property
    def alive(self):
        return self.life > 0
