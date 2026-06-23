import random
import time

from engine.collision import trail_hits_circle
from engine.fruit import Fruit
from engine.particle import ParticleSystem
from engine.sliced_fruit import SlicedFruit


class GameEngine:
    MENU = "menu"
    COUNTDOWN = "countdown"
    RUNNING = "running"
    GAME_OVER = "game_over"
    DUO_BETWEEN = "duo_between"
    RESULTS = "results"
    SOLO_RESULTS = "solo_results"
    SOLO = "solo"
    DUO = "duo"

    def __init__(self, width=1280, height=720, sprite_loader=None, sound_manager=None, game_time=60):
        self.width = width
        self.height = height
        self.sprite_loader = sprite_loader
        self.sound_manager = sound_manager
        self.game_time = game_time
        self.particles = ParticleSystem()
        self.selected_mode = self.SOLO
        self.active_mode = self.SOLO
        self.current_player = 1
        self.player_scores = [0, 0]
        self.last_match_scores = [0, 0]
        self.last_score = 0
        self.reset(to_menu=True)

    def reset(self, to_menu=False):
        self.objects = []
        self.sliced_fruits = []
        self.particles = ParticleSystem()
        self.score = 0
        self.lives = 5
        self.state = self.MENU if to_menu else self.COUNTDOWN
        self.menu_entered_at = time.time() if to_menu else 0
        self.start_time = time.time()
        self.countdown_started_at = time.time()
        self.countdown_seconds = 3.6
        self.last_spawn_time = time.time()
        self.spawn_interval = 1.05
        self.spawned = 0

    @property
    def game_over(self):
        return self.state == self.GAME_OVER

    def start(self):
        if self.state in (self.COUNTDOWN, self.RUNNING):
            return

        if self.state in (self.MENU, self.RESULTS, self.SOLO_RESULTS):
            self.active_mode = self.selected_mode
            self.current_player = 1
            self.player_scores = [0, 0]
        elif self.state == self.DUO_BETWEEN:
            self.current_player = 2

        self._prepare_round()
        if self.sound_manager:
            self.sound_manager.play("start")

    def go_to_menu(self):
        self.reset(to_menu=True)

    def toggle_mode(self):
        if self.state not in (self.MENU, self.RESULTS, self.SOLO_RESULTS):
            return
        self.selected_mode = self.DUO if self.selected_mode == self.SOLO else self.SOLO
        self.menu_entered_at = time.time()

    def can_start_from_gesture(self):
        return self.state in (self.MENU, self.DUO_BETWEEN, self.RESULTS, self.SOLO_RESULTS)

    def remaining_time(self):
        if self.state in (self.MENU, self.COUNTDOWN, self.DUO_BETWEEN, self.RESULTS, self.SOLO_RESULTS):
            return self.game_time
        elapsed = int(time.time() - self.start_time)
        return max(0, self.game_time - elapsed)

    def countdown_value(self):
        elapsed = time.time() - self.countdown_started_at
        if elapsed >= 3:
            return 0
        remaining = 3 - int(elapsed)
        return max(0, remaining)

    def update(self, trail, dt):
        self.particles.update(dt)
        for sliced in self.sliced_fruits:
            sliced.update(dt)
        self.sliced_fruits = [s for s in self.sliced_fruits if s.alive]

        if self.state == self.COUNTDOWN:
            if time.time() - self.countdown_started_at >= self.countdown_seconds:
                self.state = self.RUNNING
                self.start_time = time.time()
                self.last_spawn_time = time.time()
            return

        if self.state != self.RUNNING:
            return

        self._spawn_if_needed()

        for obj in self.objects[:]:
            obj.update(dt)

            if trail_hits_circle(trail, (obj.x, obj.y), obj.radius):
                self._slice_object(obj)
                if obj in self.objects:
                    self.objects.remove(obj)
                continue

            if obj.is_offscreen():
                self.objects.remove(obj)
                if not obj.is_bomb and not obj.missed_counted:
                    obj.missed_counted = True
                    self.lives -= 1
                    self._check_game_over()

        if self.remaining_time() <= 0:
            self._finish_round()

    def _spawn_if_needed(self):
        now = time.time()
        difficulty = min(0.22, self.spawned * 0.0035)
        interval = max(0.68, self.spawn_interval - difficulty)
        if now - self.last_spawn_time < interval:
            return

        group_size = 1 if random.random() < 0.82 else 2
        spawned_bomb = False
        for _ in range(group_size):
            obj = self._make_object()
            spawned_bomb = spawned_bomb or obj.is_bomb
            self.objects.append(obj)
            self.spawned += 1
        if self.sound_manager:
            self.sound_manager.play("bomb_launch" if spawned_bomb else "launch")
        self.last_spawn_time = now

    def _make_object(self):
        is_bomb = random.random() < 0.08
        if is_bomb:
            sprite = self.sprite_loader.bomb_sprite() if self.sprite_loader else None
            return Fruit(self.width, self.height, "bomb", sprite, True)

        sprite_name, sprite = (None, None)
        if self.sprite_loader:
            sprite_name, sprite = self.sprite_loader.random_fruit_sprite()
        return Fruit(self.width, self.height, sprite_name, sprite, False)

    def _slice_object(self, obj):
        if obj.is_bomb:
            if self.sound_manager:
                self.sound_manager.play("bomb")
            splash = self.sprite_loader.load("effects", "BombRay.png") if self.sprite_loader else None
            self.particles.bomb_burst(obj.x, obj.y, splash)
            self._finish_round()
            return

        self.score += 10
        if self.sound_manager:
            self.sound_manager.play("slice")
            self.sound_manager.play("fruit")

        splash = None
        if self.sprite_loader:
            splash = random.choice([
                self.sprite_loader.load("textures", "SplashSlice.png"),
                self.sprite_loader.load("textures", "SplashSlice2.png"),
                self.sprite_loader.load("textures", "splat11.png"),
                self.sprite_loader.load("textures", "splat12.png"),
                self.sprite_loader.load("textures", "splat13.png"),
                self.sprite_loader.load("textures", "splat14.png"),
            ])
        self.particles.fruit_burst(obj.x, obj.y, obj.color, splash)
        self.sliced_fruits.append(SlicedFruit(obj.x - obj.radius * 0.35, obj.y, obj.sprite, obj.radius, -1))
        self.sliced_fruits.append(SlicedFruit(obj.x + obj.radius * 0.35, obj.y, obj.sprite, obj.radius, 1))

    def _check_game_over(self):
        if self.lives <= 0:
            self._finish_round()

    def _set_game_over(self):
        if self.state == self.MENU:
            return
        if self.sound_manager:
            self.sound_manager.play("game_over")
        self._finish_round()

    def _return_to_menu(self):
        self.reset(to_menu=True)

    def _prepare_round(self):
        self.objects = []
        self.sliced_fruits = []
        self.particles = ParticleSystem()
        self.score = 0
        self.lives = 5
        self.state = self.COUNTDOWN
        self.menu_entered_at = 0
        self.start_time = time.time()
        self.countdown_started_at = time.time()
        self.last_spawn_time = time.time()
        self.spawned = 0

    def _finish_round(self):
        self.last_score = self.score
        if self.active_mode == self.DUO:
            self.player_scores[self.current_player - 1] = self.score
            if self.current_player == 1:
                self._clear_playfield(self.DUO_BETWEEN)
                return

            self.last_match_scores = self.player_scores[:]
            self._clear_playfield(self.RESULTS)
            return

        self._clear_playfield(self.SOLO_RESULTS)

    def _clear_playfield(self, next_state):
        self.objects = []
        self.sliced_fruits = []
        self.particles = ParticleSystem()
        self.score = 0
        self.lives = 5
        self.state = next_state
        self.menu_entered_at = time.time()
