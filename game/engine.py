import time
from game.objects import GameObject
from game.collision import has_collision


class GameEngine:
    def __init__(self, width=1280, height=720, game_time=45, spawn_interval=0.8):
        self.width = width
        self.height = height
        self.game_time = game_time
        self.spawn_interval = spawn_interval
        self.reset()

    def reset(self):
        self.objects = []
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.start_time = time.time()
        self.last_spawn_time = time.time()

    def remaining_time(self):
        elapsed = int(time.time() - self.start_time)
        return max(0, self.game_time - elapsed)

    def update(self, finger_position=None):
        current_time = time.time()

        if self.game_over:
            return

        if current_time - self.last_spawn_time > self.spawn_interval:
            self.objects.append(GameObject(self.width, self.height))
            self.last_spawn_time = current_time

        for obj in self.objects[:]:
            obj.update()

            if finger_position:
                finger_x, finger_y = finger_position
                if has_collision(finger_x, finger_y, obj.x, obj.y, obj.radius):
                    if obj.is_bomb:
                        self.lives -= 1
                    else:
                        self.score += 10

                    self.objects.remove(obj)
                    self._check_game_over()
                    continue

            if obj.y > self.height + 80:
                self.objects.remove(obj)
                if not obj.is_bomb:
                    self.lives -= 1
                    self._check_game_over()

        if self.remaining_time() <= 0:
            self.game_over = True

    def _check_game_over(self):
        if self.lives <= 0:
            self.game_over = True
