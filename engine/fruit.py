import random


FRUIT_COLORS = [
    (40, 40, 230),
    (0, 185, 255),
    (45, 210, 45),
    (210, 60, 210),
    (35, 150, 255),
]


class Fruit:
    """A fruit or bomb launched from the bottom in an arc."""

    def __init__(self, width, height, sprite_name=None, sprite=None, is_bomb=False):
        self.width = width
        self.height = height
        self.is_bomb = is_bomb
        self.sprite_name = sprite_name
        self.sprite = sprite
        self.radius = random.randint(48, 66) if not is_bomb else 42
        self.size = self.radius * 2
        self.x = random.randint(120, width - 120)
        self.y = height + self.radius + random.randint(10, 90)
        target_x = random.randint(160, width - 160)
        flight_time = random.uniform(2.05, 2.65)
        self.vx = (target_x - self.x) / flight_time
        self.vy = random.uniform(-840, -690)
        self.gravity = random.uniform(610, 740)
        self.rotation = random.uniform(0, 360)
        self.angular_velocity = random.uniform(-230, 230)
        self.sliced = False
        self.missed_counted = False
        self.color = (35, 35, 35) if is_bomb else random.choice(FRUIT_COLORS)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.rotation = (self.rotation + self.angular_velocity * dt) % 360

    def is_offscreen(self):
        return self.y > self.height + self.radius * 2 and self.vy > 0
