import os
import random

import cv2
import numpy as np


class SpriteLoader:
    """Loads 2D assets and draws them on OpenCV BGR frames."""

    def __init__(self, assets_dir="assets"):
        self.assets_dir = assets_dir
        self.cache = {}
        self.half_cache = {}
        self.fruit_sprites = []
        self._build_procedural_fruits()

    def path(self, *parts):
        return os.path.join(self.assets_dir, *parts)

    def load(self, *parts):
        path = self.path(*parts)
        if path in self.cache:
            return self.cache[path]

        image = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        self.cache[path] = image
        return image

    def crop(self, image, x, y, w, h):
        if image is None:
            return None
        return image[y:y + h, x:x + w].copy()

    def draw(self, frame, image, center, size=None, angle=0, alpha=1.0, circular_mask=False):
        if image is None:
            return frame

        sprite = image.copy()
        if size:
            w, h = max(1, int(size[0])), max(1, int(size[1]))
            sprite = cv2.resize(sprite, (w, h), interpolation=cv2.INTER_AREA)

        if angle:
            sprite = self.rotate(sprite, angle)

        if circular_mask:
            sprite = self.with_circular_alpha(sprite)

        return self._alpha_blend(frame, sprite, int(center[0]), int(center[1]), alpha)

    def rotate(self, image, angle):
        h, w = image.shape[:2]
        matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        cos = abs(matrix[0, 0])
        sin = abs(matrix[0, 1])
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        matrix[0, 2] += (new_w / 2) - w / 2
        matrix[1, 2] += (new_h / 2) - h / 2
        border = (0, 0, 0, 0) if image.shape[2] == 4 else (0, 0, 0)
        return cv2.warpAffine(image, matrix, (new_w, new_h), flags=cv2.INTER_LINEAR, borderValue=border)

    def with_circular_alpha(self, image):
        bgr = image[:, :, :3] if image.shape[2] == 4 else image
        h, w = bgr.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        radius = int(min(w, h) * 0.48)
        cv2.circle(mask, (w // 2, h // 2), radius, 255, -1)
        mask = cv2.GaussianBlur(mask, (9, 9), 0)
        return np.dstack((bgr, mask))

    def _alpha_blend(self, frame, sprite, center_x, center_y, alpha=1.0):
        h, w = sprite.shape[:2]
        x1 = center_x - w // 2
        y1 = center_y - h // 2
        x2 = x1 + w
        y2 = y1 + h

        fx1, fy1 = max(0, x1), max(0, y1)
        fx2, fy2 = min(frame.shape[1], x2), min(frame.shape[0], y2)
        if fx1 >= fx2 or fy1 >= fy2:
            return frame

        sx1, sy1 = fx1 - x1, fy1 - y1
        sx2, sy2 = sx1 + (fx2 - fx1), sy1 + (fy2 - fy1)
        roi = frame[fy1:fy2, fx1:fx2]
        part = sprite[sy1:sy2, sx1:sx2]

        if part.shape[2] == 4:
            mask = (part[:, :, 3:4].astype(np.float32) / 255.0) * alpha
            rgb = part[:, :, :3].astype(np.float32)
        else:
            mask = np.full((part.shape[0], part.shape[1], 1), alpha, dtype=np.float32)
            rgb = part[:, :, :3].astype(np.float32)

        blended = rgb * mask + roi.astype(np.float32) * (1.0 - mask)
        frame[fy1:fy2, fx1:fx2] = blended.astype(np.uint8)
        return frame

    def _load_fruit_atlas(self):
        atlas = self.load("textures", "FruitAtlas.png")
        if atlas is None:
            return

        # Manual regions from the provided atlas. They are treated as circular
        # cutouts because the file is a packed texture without transparency.
        regions = [
            (1040, 760, 330, 260),   # apple
            (1550, 260, 240, 260),   # strawberry
            (250, 255, 560, 350),    # banana
            (512, 0, 255, 255),      # red fruit
            (0, 0, 255, 520),        # watermelon
            (1500, 720, 260, 260),   # peach
            (520, 760, 250, 260),    # mango
            (766, 515, 255, 245),    # kiwi
        ]
        for index, rect in enumerate(regions):
            crop = self.crop(atlas, *rect)
            if crop is not None and crop.size:
                self.fruit_sprites.append((f"fruit_{index}", crop))

    def random_fruit_sprite(self):
        if not self.fruit_sprites:
            return None, None
        return random.choice(self.fruit_sprites)

    def bomb_sprite(self):
        cache_key = "__procedural_bomb__"
        if cache_key not in self.cache:
            self.cache[cache_key] = self._bomb_sprite()
        return self.cache[cache_key]

    def half_sprite(self, image, side):
        if image is None:
            return None
        cache_key = (id(image), side)
        if cache_key in self.half_cache:
            return self.half_cache[cache_key]

        bgra = self._ensure_bgra(image)
        h, w = bgra.shape[:2]
        result = np.zeros_like(bgra)
        mask = np.zeros((h, w), dtype=np.uint8)

        if side == "left":
            points = np.array([(0, 0), (int(w * 0.58), 0), (int(w * 0.43), h), (0, h)], dtype=np.int32)
            edge_start = (int(w * 0.58), 0)
            edge_end = (int(w * 0.43), h)
        else:
            points = np.array([(int(w * 0.58), 0), (w, 0), (w, h), (int(w * 0.43), h)], dtype=np.int32)
            edge_start = (int(w * 0.58), 0)
            edge_end = (int(w * 0.43), h)

        cv2.fillPoly(mask, [points], 255, cv2.LINE_AA)
        result[:, :, :3] = bgra[:, :, :3]
        result[:, :, 3] = cv2.min(bgra[:, :, 3], mask)

        edge_color = (235, 245, 255, 210)
        juice_color = (35, 230, 255, 170)
        cv2.line(result, edge_start, edge_end, edge_color, 8, cv2.LINE_AA)
        cv2.line(result, edge_start, edge_end, juice_color, 3, cv2.LINE_AA)
        result[:, :, 3] = cv2.min(cv2.min(result[:, :, 3], mask), bgra[:, :, 3])
        self.half_cache[cache_key] = result
        return result

    def _ensure_bgra(self, image):
        if image.shape[2] == 4:
            return image.copy()
        alpha = np.full(image.shape[:2], 255, dtype=np.uint8)
        return np.dstack((image[:, :, :3], alpha))

    def _build_procedural_fruits(self):
        self.fruit_sprites = [
            ("apple", self._fruit_apple()),
            ("orange", self._fruit_orange()),
            ("watermelon", self._fruit_watermelon()),
            ("lemon", self._fruit_lemon()),
            ("grapes", self._fruit_grapes()),
            ("kiwi", self._fruit_kiwi()),
        ]

    def _bomb_sprite(self):
        image = self._blank_sprite()
        cv2.circle(image, (128, 136), 78, (30, 34, 38, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (128, 136), 78, (86, 94, 100, 255), 5, cv2.LINE_AA)
        cv2.circle(image, (98, 102), 24, (115, 125, 132, 135), -1, cv2.LINE_AA)
        cv2.line(image, (87, 94), (169, 176), (0, 0, 235, 255), 18, cv2.LINE_AA)
        cv2.line(image, (169, 94), (87, 176), (0, 0, 235, 255), 18, cv2.LINE_AA)
        cv2.line(image, (85, 94), (171, 176), (10, 55, 255, 255), 8, cv2.LINE_AA)
        cv2.line(image, (171, 94), (85, 176), (10, 55, 255, 255), 8, cv2.LINE_AA)
        cv2.line(image, (157, 74), (187, 40), (50, 68, 74, 255), 9, cv2.LINE_AA)
        cv2.circle(image, (193, 34), 11, (0, 200, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (197, 30), 5, (120, 245, 255, 255), -1, cv2.LINE_AA)
        return image

    def _blank_sprite(self, size=256):
        return np.zeros((size, size, 4), dtype=np.uint8)

    def _soft_highlight(self, image, center, radius):
        cv2.circle(image, center, radius, (255, 255, 255, 90), -1, cv2.LINE_AA)
        cv2.circle(image, (center[0] - 8, center[1] - 8), max(3, radius // 2), (255, 255, 255, 120), -1, cv2.LINE_AA)

    def _fruit_apple(self):
        image = self._blank_sprite()
        cv2.circle(image, (116, 132), 66, (35, 35, 220, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (148, 132), 66, (30, 30, 205, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (132, 156), 72, (25, 20, 190, 255), -1, cv2.LINE_AA)
        cv2.ellipse(image, (131, 82), (28, 16), 0, 0, 360, (18, 18, 90, 255), -1, cv2.LINE_AA)
        cv2.line(image, (134, 78), (145, 42), (42, 95, 55, 255), 9, cv2.LINE_AA)
        cv2.ellipse(image, (166, 52), (31, 15), -22, 0, 360, (35, 170, 65, 255), -1, cv2.LINE_AA)
        self._soft_highlight(image, (91, 104), 18)
        return image

    def _fruit_orange(self):
        image = self._blank_sprite()
        cv2.circle(image, (128, 132), 75, (0, 132, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (128, 132), 58, (0, 170, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (128, 132), 78, (0, 85, 220, 255), 5, cv2.LINE_AA)
        for angle in range(0, 360, 45):
            end_x = int(128 + np.cos(np.deg2rad(angle)) * 54)
            end_y = int(132 + np.sin(np.deg2rad(angle)) * 54)
            cv2.line(image, (128, 132), (end_x, end_y), (0, 115, 230, 160), 2, cv2.LINE_AA)
        self._soft_highlight(image, (94, 96), 17)
        return image

    def _fruit_watermelon(self):
        image = self._blank_sprite()
        cv2.ellipse(image, (128, 138), (88, 68), -10, 0, 360, (45, 165, 50, 255), -1, cv2.LINE_AA)
        cv2.ellipse(image, (128, 138), (73, 55), -10, 0, 360, (70, 215, 75, 255), -1, cv2.LINE_AA)
        cv2.ellipse(image, (128, 138), (58, 42), -10, 0, 360, (55, 55, 225, 255), -1, cv2.LINE_AA)
        for point in [(105, 126), (131, 114), (153, 139), (119, 155), (145, 162)]:
            cv2.ellipse(image, point, (5, 10), 15, 0, 360, (20, 20, 25, 255), -1, cv2.LINE_AA)
        self._soft_highlight(image, (88, 105), 13)
        return image

    def _fruit_lemon(self):
        image = self._blank_sprite()
        points = np.array([(52, 130), (82, 70), (158, 62), (208, 124), (174, 190), (92, 194)], dtype=np.int32)
        cv2.fillPoly(image, [points], (35, 220, 245, 255), cv2.LINE_AA)
        cv2.polylines(image, [points], True, (0, 160, 210, 255), 5, cv2.LINE_AA)
        cv2.ellipse(image, (132, 130), (56, 44), -12, 0, 360, (65, 245, 255, 255), -1, cv2.LINE_AA)
        self._soft_highlight(image, (96, 98), 14)
        return image

    def _fruit_grapes(self):
        image = self._blank_sprite()
        for center in [(112, 84), (145, 86), (94, 118), (128, 122), (162, 120), (111, 154), (146, 156), (128, 188)]:
            cv2.circle(image, center, 28, (115, 30, 135, 255), -1, cv2.LINE_AA)
            cv2.circle(image, (center[0] - 3, center[1] - 5), 24, (170, 55, 185, 255), -1, cv2.LINE_AA)
            cv2.circle(image, (center[0] - 10, center[1] - 12), 7, (230, 150, 235, 110), -1, cv2.LINE_AA)
        cv2.line(image, (128, 64), (139, 34), (45, 120, 55, 255), 8, cv2.LINE_AA)
        cv2.ellipse(image, (160, 42), (28, 13), -20, 0, 360, (60, 180, 70, 255), -1, cv2.LINE_AA)
        return image

    def _fruit_kiwi(self):
        image = self._blank_sprite()
        cv2.circle(image, (128, 132), 76, (48, 106, 135, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (128, 132), 63, (70, 205, 85, 255), -1, cv2.LINE_AA)
        cv2.circle(image, (128, 132), 24, (210, 245, 210, 255), -1, cv2.LINE_AA)
        for angle in range(0, 360, 22):
            x = int(128 + np.cos(np.deg2rad(angle)) * 42)
            y = int(132 + np.sin(np.deg2rad(angle)) * 42)
            cv2.ellipse(image, (x, y), (4, 7), angle, 0, 360, (20, 35, 30, 255), -1, cv2.LINE_AA)
        self._soft_highlight(image, (91, 93), 15)
        return image
