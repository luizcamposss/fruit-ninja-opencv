import math


def has_collision(x1, y1, x2, y2, radius):
    distance = math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)
    return distance < radius
