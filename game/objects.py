import random
import cv2


class GameObject:
    def __init__(self, width, height, fruit_radius=35, bomb_radius=40):
        self.width = width
        self.height = height
        self.x = random.randint(80, width - 80)
        self.y = -50
        self.speed = random.randint(4, 9)
        self.is_bomb = random.random() < 0.18

        if self.is_bomb:
            self.radius = bomb_radius
            self.color = (40, 40, 40)
            self.text = "BOMB"
        else:
            self.radius = fruit_radius
            fruits = [
                ((0, 0, 255), "APPLE"),
                ((0, 255, 255), "BANANA"),
                ((0, 255, 0), "LIME"),
                ((255, 0, 255), "GRAPE"),
            ]
            self.color, self.text = random.choice(fruits)

    def update(self):
        self.y += self.speed

    def draw(self, frame):
        cv2.circle(frame, (self.x, self.y), self.radius, self.color, -1)
        cv2.circle(frame, (self.x, self.y), self.radius, (255, 255, 255), 3)
        cv2.putText(
            frame,
            self.text,
            (self.x - 45, self.y + 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )
