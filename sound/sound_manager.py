import os
import random


class SoundManager:
    """Optional pygame.mixer wrapper. The game keeps running without pygame."""

    def __init__(self, sound_dir="assets/sound"):
        self.enabled = False
        self.sounds = {}
        self.music_started = False

        try:
            import pygame

            self.pygame = pygame
            pygame.mixer.pre_init(44100, -16, 2, 512)
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16)
            self.enabled = True
        except Exception:
            self.pygame = None
            return

        self._load_group("slice", sound_dir, [f"BladeRegularSwipe0{i}.mp3" for i in range(1, 8)])
        self._load_group("fruit", sound_dir, [
            "FruitImpactBigWet01.mp3",
            "FruitImpactBigWet02.mp3",
            "FruitImpactBigWet03.mp3",
            "FruitImpactMediumWet01.mp3",
            "FruitImpactMediumWet02.mp3",
            "FruitImpactSmallWet01.mp3",
            "FruitImpactApple.mp3",
        ])
        self._load_one("bomb", os.path.join(sound_dir, "BombExplodeGameOver.mp3"))
        self._load_one("launch", os.path.join(sound_dir, "FruitLaunch.mp3"))
        self._load_one("bomb_launch", os.path.join(sound_dir, "BombLaunch.mp3"))
        self._load_one("game_over", os.path.join(sound_dir, "UIGameOver.mp3"))
        self._load_one("start", os.path.join(sound_dir, "UIGameStart.mp3"))
        self._load_group("ui", sound_dir, [
            "UIGank.mp3",
            "UICombo3Fruit.mp3",
            "UICritical.mp3",
        ])
        self.music_paths = [
            os.path.join(sound_dir, "MusicMenu.mp3"),
            os.path.join(sound_dir, "AmbArenaClassicLP.mp3"),
        ]
        self.volumes = {
            "slice": 0.75,
            "fruit": 0.62,
            "bomb": 0.92,
            "launch": 0.35,
            "bomb_launch": 0.45,
            "game_over": 0.78,
            "start": 0.72,
            "ui": 0.46,
        }
        self._apply_volumes()

    def _load_group(self, name, folder, filenames):
        loaded = []
        for filename in filenames:
            path = os.path.join(folder, filename)
            if os.path.exists(path):
                loaded.append(self.pygame.mixer.Sound(path))
        self.sounds[name] = loaded

    def _load_one(self, name, path):
        self.sounds[name] = [self.pygame.mixer.Sound(path)] if os.path.exists(path) else []

    def _apply_volumes(self):
        for name, sounds in self.sounds.items():
            volume = self.volumes.get(name, 0.7)
            for sound in sounds:
                sound.set_volume(volume)

    def play(self, name):
        if not self.enabled:
            return
        choices = self.sounds.get(name, [])
        if choices:
            try:
                random.choice(choices).play(fade_ms=12)
            except Exception:
                self.enabled = False

    def start_music(self):
        if not self.enabled or self.music_started:
            return
        for music_path in self.music_paths:
            if not os.path.exists(music_path):
                continue
            try:
                self.pygame.mixer.music.load(music_path)
                self.pygame.mixer.music.set_volume(0.18)
                self.pygame.mixer.music.play(-1)
                self.music_started = True
                return
            except Exception:
                self.music_started = False
