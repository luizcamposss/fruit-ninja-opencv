import cv2
import numpy as np

from engine.game_engine import GameEngine


class Renderer:
    def __init__(self, width, height, sprite_loader):
        self.width = width
        self.height = height
        self.sprites = sprite_loader
        self.background = self.sprites.load("textures", "Dojo_Basic.png")
        self.background_resized = None
        if self.background is not None:
            self.background_resized = cv2.resize(self.background[:, :, :3], (self.width, self.height), interpolation=cv2.INTER_AREA)
        self.shadow = self.sprites.load("textures", "Fruit_shadow.png")
        self.logo_fruit = self.sprites.load("UI", "LogoFruit.png")
        self.logo_ninja = self.sprites.load("UI", "LogoNinja.png")
        self.title_backing = self.sprites.load("UI", "blackAreaforTitle.png")
        self.wood_header = self.sprites.load("UI", "HeaderWood.png")
        self.parchment = self.sprites.load("UI", "ParchmentBackingSmall.png")

    def draw_scene(self, frame, engine, trail, finger_position):
        self.draw_background(frame)
        if self._is_duo_screen(engine):
            self.draw_duo_split(frame, engine)
        engine.particles.draw(frame, self.sprites)

        for obj in engine.objects:
            self.draw_object(frame, obj)
        for sliced in engine.sliced_fruits:
            self.draw_sliced(frame, sliced)

        self.draw_blade(frame, trail, finger_position)
        if engine.state not in (GameEngine.MENU, GameEngine.DUO_BETWEEN, GameEngine.RESULTS, GameEngine.SOLO_RESULTS):
            self.draw_hud(frame, engine)

        if engine.state == GameEngine.MENU:
            self.draw_menu(frame, engine)
        elif engine.state == GameEngine.DUO_BETWEEN:
            self.draw_duo_between(frame, engine)
        elif engine.state == GameEngine.RESULTS:
            self.draw_results(frame, engine)
        elif engine.state == GameEngine.SOLO_RESULTS:
            self.draw_solo_results(frame, engine)
        elif engine.state == GameEngine.COUNTDOWN:
            self.draw_countdown(frame, engine)
        elif engine.state == GameEngine.GAME_OVER:
            self.draw_game_over(frame, engine.score)

    def draw_background(self, frame):
        if self.background_resized is not None:
            cv2.addWeighted(self.background_resized, 0.72, frame, 0.28, 0, frame)
        else:
            frame[:] = (35, 25, 25)

    def draw_object(self, frame, obj):
        if self.shadow is not None and obj.y < self.height + 50:
            shadow_size = int(obj.radius * 1.65)
            self.sprites.draw(frame, self.shadow, (obj.x + 12, obj.y + obj.radius * 0.75), (shadow_size, shadow_size // 2), 0, 0.45)

        if obj.sprite is not None:
            self.sprites.draw(
                frame,
                obj.sprite,
                (obj.x, obj.y),
                (obj.size, obj.size),
                obj.rotation,
                1.0,
                circular_mask=obj.sprite.shape[2] != 4,
            )
        else:
            self._draw_fallback_object(frame, obj)

        if obj.is_bomb and obj.sprite is None:
            cv2.circle(frame, (int(obj.x), int(obj.y)), obj.radius, (30, 30, 30), 2)
            cv2.putText(frame, "X", (int(obj.x - 16), int(obj.y + 18)), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 255), 5)

    def draw_sliced(self, frame, sliced):
        if sliced.sprite is not None:
            side = "left" if sliced.direction < 0 else "right"
            half = self.sprites.half_sprite(sliced.sprite, side)
            self.sprites.draw(frame, half, (sliced.x, sliced.y), (sliced.size, sliced.size), sliced.rotation, 0.9, False)
        else:
            color = (60, 180, 255) if sliced.direction > 0 else (40, 40, 230)
            cv2.ellipse(frame, (int(sliced.x), int(sliced.y)), (int(sliced.radius * 0.55), int(sliced.radius * 0.35)), sliced.rotation, 0, 360, color, -1)

    def _draw_fallback_object(self, frame, obj):
        center = (int(obj.x), int(obj.y))
        if obj.is_bomb:
            cv2.circle(frame, center, obj.radius, (35, 35, 35), -1)
            cv2.circle(frame, center, obj.radius, (90, 90, 90), 3)
            cv2.line(frame, (center[0] - 22, center[1] - 22), (center[0] + 22, center[1] + 22), (0, 0, 255), 7)
            cv2.line(frame, (center[0] + 22, center[1] - 22), (center[0] - 22, center[1] + 22), (0, 0, 255), 7)
            return

        cv2.circle(frame, center, obj.radius, obj.color, -1)
        cv2.circle(frame, (center[0] - obj.radius // 4, center[1] - obj.radius // 4), obj.radius // 3, (255, 255, 255), -1)
        cv2.circle(frame, center, obj.radius, (255, 255, 255), 2)

    def draw_blade(self, frame, trail, finger_position):
        blade_trail = trail[-6:]
        if len(blade_trail) > 1:
            for i in range(1, len(blade_trail)):
                age = i / max(1, len(blade_trail) - 1)
                thickness = int(1 + 7 * age)
                color = (255, int(220 + 30 * age), int(80 + 150 * age))
                cv2.line(frame, blade_trail[i - 1], blade_trail[i], color, thickness, cv2.LINE_AA)
                cv2.line(frame, blade_trail[i - 1], blade_trail[i], (255, 255, 255), max(1, thickness // 4), cv2.LINE_AA)

        if finger_position:
            cv2.circle(frame, finger_position, 8, (255, 255, 255), -1)
            cv2.circle(frame, finger_position, 16, (0, 240, 255), 2)

    def draw_hud(self, frame, engine):
        if engine.active_mode == GameEngine.DUO:
            self.draw_duo_hud(frame, engine)
            return

        hud_region = frame[0:88, 0:self.width]
        dark = np.full_like(hud_region, (12, 10, 8))
        cv2.addWeighted(dark, 0.52, hud_region, 0.48, 0, hud_region)
        cv2.line(frame, (0, 88), (self.width, 88), (0, 185, 230), 2, cv2.LINE_AA)

        self._text(frame, f"SCORE {engine.score}", (28, 54), 1.1, (255, 255, 255), 3)
        self._draw_lives(frame, engine.lives, (330, 43))
        self._text(frame, f"TEMPO {engine.remaining_time()}s", (520, 54), 0.92, (255, 245, 190), 3)
        if engine.active_mode == GameEngine.DUO:
            self._text(frame, f"JOGADOR {engine.current_player}", (760, 54), 0.75, (0, 235, 255), 2)
            self._text(frame, "R menu", (1085, 54), 0.7, (235, 235, 235), 2)
        else:
            self._text(frame, "2 punhos sair   R menu", (860, 54), 0.7, (235, 235, 235), 2)

    def draw_duo_hud(self, frame, engine):
        hud_region = frame[0:112, 0:self.width]
        dark = np.full_like(hud_region, (10, 8, 7))
        cv2.addWeighted(dark, 0.64, hud_region, 0.36, 0, hud_region)
        cv2.line(frame, (0, 112), (self.width, 112), (90, 72, 42), 2, cv2.LINE_AA)

        scores = self._duo_scores(engine)
        self._draw_player_score(frame, 1, scores[0], (46, 34), engine.current_player == 1)
        self._draw_player_score(frame, 2, scores[1], (914, 34), engine.current_player == 2)
        self._text(frame, f"TEMPO {engine.remaining_time()}s", (535, 42), 0.78, (255, 245, 190), 2)
        self._draw_duo_lives(frame, engine.lives, (535, 82))

    def draw_duo_split(self, frame, engine):
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width // 2, self.height), (40, 20, 8), -1)
        cv2.rectangle(overlay, (self.width // 2, 0), (self.width, self.height), (8, 24, 42), -1)
        cv2.addWeighted(overlay, 0.14, frame, 0.86, 0, frame)

        if engine.state == GameEngine.MENU:
            self._text(frame, "JOGADOR 1", (90, 105), 0.85, (255, 245, 190), 3)
            self._text(frame, "JOGADOR 2", (910, 105), 0.85, (190, 235, 255), 3)
            return

        if engine.state in (GameEngine.DUO_BETWEEN, GameEngine.RESULTS):
            scores = self._duo_scores(engine)
            self._draw_player_card(frame, 1, scores[0], (95, 190), engine.current_player == 1)
            self._draw_player_card(frame, 2, scores[1], (735, 190), engine.current_player == 2)

    def _is_duo_screen(self, engine):
        return (
            engine.active_mode == GameEngine.DUO
            or engine.state in (GameEngine.DUO_BETWEEN, GameEngine.RESULTS)
        ) and engine.state != GameEngine.MENU

    def _duo_scores(self, engine):
        if engine.state == GameEngine.RESULTS:
            return engine.last_match_scores
        if engine.current_player == 1:
            return [engine.score, engine.player_scores[1]]
        return [engine.player_scores[0], engine.score]

    def _draw_player_score(self, frame, player, score, pos, active):
        x, y = pos
        fill = (0, 118, 178) if active else (35, 34, 33)
        border = (255, 245, 190) if active else (125, 125, 125)
        cv2.rectangle(frame, (x, y), (x + 320, y + 58), fill, -1)
        cv2.rectangle(frame, (x, y), (x + 320, y + 58), border, 2)
        self._text(frame, f"J{player}", (x + 20, y + 39), 0.78, (255, 255, 255), 2)
        self._text(frame, f"{score:04d}", (x + 112, y + 43), 1.05, (210, 245, 255), 3)

    def _draw_duo_lives(self, frame, lives, pos):
        x, y = pos
        self._text(frame, "VIDAS", (x, y + 9), 0.62, (245, 245, 245), 2)
        for index in range(5):
            color = (30, 40, 225) if index < lives else (70, 70, 85)
            self._draw_heart(frame, (x + 92 + index * 24, y), color, scale=0.78)

    def _draw_player_card(self, frame, player, score, pos, active):
        x, y = pos
        fill = (28, 24, 20) if not active else (0, 95, 145)
        cv2.rectangle(frame, (x, y), (x + 450, y + 190), fill, -1)
        cv2.rectangle(frame, (x, y), (x + 450, y + 190), (0, 220, 255), 3)
        label = f"JOGADOR {player}"
        self._text(frame, label, (x + 90, y + 70), 1.0, (255, 255, 255), 3)
        self._text(frame, f"{score} PONTOS", (x + 105, y + 135), 0.95, (255, 245, 190), 3)

    def _draw_lives(self, frame, lives, start):
        self._text(frame, "VIDAS", (start[0], start[1] + 10), 0.72, (245, 245, 245), 2)
        x = start[0] + 95
        y = start[1]
        for index in range(5):
            color = (30, 40, 225) if index < lives else (70, 70, 85)
            self._draw_heart(frame, (x + index * 31, y), color)

    def _draw_heart(self, frame, center, color, scale=1.0):
        x, y = center
        def s(value):
            return int(round(value * scale))

        points = np.array([
            (x, y + s(12)),
            (x - s(16), y - s(2)),
            (x - s(10), y - s(14)),
            (x, y - s(8)),
            (x + s(10), y - s(14)),
            (x + s(16), y - s(2)),
        ], dtype=np.int32)
        cv2.fillPoly(frame, [points], color, cv2.LINE_AA)
        cv2.circle(frame, (x - s(7), y - s(5)), s(8), color, -1, cv2.LINE_AA)
        cv2.circle(frame, (x + s(7), y - s(5)), s(8), color, -1, cv2.LINE_AA)
        cv2.polylines(frame, [points], True, (255, 255, 255), 1, cv2.LINE_AA)

    def draw_menu(self, frame, engine):
        self._scrim(frame, 0.24)
        if self.logo_fruit is not None and self.logo_ninja is not None:
            logo_shadow = frame.copy()
            cv2.ellipse(logo_shadow, (640, 250), (430, 92), 0, 0, 360, (0, 0, 0), -1, cv2.LINE_AA)
            cv2.addWeighted(logo_shadow, 0.28, frame, 0.72, 0, frame)
            self.sprites.draw(frame, self.logo_fruit, (455, 215), (350, 175), -4, 1.0)
            self.sprites.draw(frame, self.logo_ninja, (805, 215), (350, 175), 4, 1.0)
            self._text(frame, "CV DELUXE", (500, 322), 1.05, (0, 235, 255), 4)
        else:
            self._text(frame, "FRUIT NINJA CV", (360, 245), 1.9, (0, 235, 255), 6)
            self._text(frame, "DELUXE", (545, 315), 1.25, (255, 255, 255), 4)

        mode_text = "MODO SOLO" if engine.selected_mode == GameEngine.SOLO else "MODO DUPLA"
        self._draw_mode_tabs(frame, engine)
        self._draw_button(frame, (410, 430), (870, 494), "UMA MAO ABERTA  INICIAR")

        if self.parchment is not None:
            self.sprites.draw(frame, self.parchment, (640, 590), (560, 135), 0, 0.94)
        self._text_centered_plain(frame, f"{mode_text}  |  T troca o modo", 640, 572, 0.68, (55, 38, 25), 2)
        self._text_centered_plain(frame, "Dois punhos fechados sai", 640, 612, 0.68, (55, 38, 25), 2)

        if self.sprites.fruit_sprites:
            self.sprites.draw(frame, self.sprites.fruit_sprites[1][1], (270, 430), (86, 86), -18, 0.9)
            self.sprites.draw(frame, self.sprites.fruit_sprites[2][1], (1005, 425), (96, 96), 16, 0.9)
            self.sprites.draw(frame, self.sprites.bomb_sprite(), (1015, 585), (74, 74), -10, 0.88)

    def _draw_mode_tabs(self, frame, engine):
        solo_selected = engine.selected_mode == GameEngine.SOLO
        duo_selected = engine.selected_mode == GameEngine.DUO
        self._draw_mode_tab(frame, (440, 370), "SOLO", solo_selected)
        self._draw_mode_tab(frame, (655, 370), "DUPLA", duo_selected)

    def _draw_mode_tab(self, frame, center, text, selected):
        x, y = center
        color = (0, 145, 210) if selected else (55, 42, 34)
        border = (255, 255, 255) if selected else (130, 115, 100)
        cv2.rectangle(frame, (x - 85, y - 26), (x + 85, y + 26), color, -1)
        cv2.rectangle(frame, (x - 85, y - 26), (x + 85, y + 26), border, 2)
        size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 2)
        self._text(frame, text, (x - size[0] // 2, y + 9), 0.75, (255, 255, 255), 2)

    def draw_duo_between(self, frame, engine):
        self._scrim(frame, 0.38)
        self._draw_panel(frame, (350, 185), (930, 535))
        self._text(frame, "RODADA 1 FINALIZADA", (420, 270), 1.05, (0, 235, 255), 4)
        self._text(frame, f"Jogador 1: {engine.player_scores[0]} pontos", (430, 345), 0.9, (255, 255, 255), 3)
        self._text(frame, "Jogador 2, prepare-se", (430, 405), 0.9, (255, 245, 190), 3)
        self._text(frame, "Uma mao aberta inicia", (430, 465), 0.78, (210, 245, 255), 2)

    def draw_results(self, frame, engine):
        self._scrim(frame, 0.42)
        self._draw_panel(frame, (330, 155), (950, 565))
        p1, p2 = engine.last_match_scores
        if p1 > p2:
            winner = "VENCEDOR: JOGADOR 1"
        elif p2 > p1:
            winner = "VENCEDOR: JOGADOR 2"
        else:
            winner = "EMPATE"

        self._text(frame, "RESULTADO DUPLA", (405, 245), 1.2, (0, 235, 255), 4)
        self._text(frame, f"Jogador 1: {p1}", (455, 325), 0.95, (255, 255, 255), 3)
        self._text(frame, f"Jogador 2: {p2}", (455, 380), 0.95, (255, 255, 255), 3)
        self._text(frame, winner, (405, 455), 0.95, (255, 245, 190), 3)
        self._text(frame, "Uma mao aberta joga novamente", (365, 505), 0.75, (210, 245, 255), 2)
        self._text(frame, "T troca SOLO/DUPLA   R menu", (420, 545), 0.7, (235, 235, 235), 2)

    def draw_solo_results(self, frame, engine):
        self._scrim(frame, 0.42)
        self._draw_panel(frame, (360, 165), (920, 555))
        center_x = self.width // 2
        self._text_centered(frame, "PONTUACAO FINAL", center_x, 255, 1.15, (0, 235, 255), 4)
        self._text_centered(frame, f"{engine.last_score} PONTOS", center_x, 350, 1.35, (255, 245, 190), 5)
        self._text_centered(frame, "Uma mao aberta joga novamente", center_x, 455, 0.75, (210, 245, 255), 2)
        self._text_centered(frame, "T troca SOLO/DUPLA   R menu", center_x, 500, 0.7, (235, 235, 235), 2)

    def _draw_panel(self, frame, top_left, bottom_right):
        cv2.rectangle(frame, top_left, bottom_right, (24, 20, 18), -1)
        cv2.rectangle(frame, top_left, bottom_right, (0, 220, 255), 3)

    def draw_countdown(self, frame, engine):
        self._scrim(frame, 0.38)
        value = engine.countdown_value()
        text = "VAI!" if value == 0 else str(value)
        scale = 3.4 if value > 0 else 2.7
        x = 560 if value > 0 else 505
        if engine.active_mode == GameEngine.DUO:
            self._text(frame, f"JOGADOR {engine.current_player}", (500, 250), 1.0, (255, 245, 190), 3)
        self._text(frame, text, (x, 360), scale, (0, 235, 255), 8)
        self._text(frame, "Prepare a mao", (505, 445), 0.9, (255, 255, 255), 3)

    def draw_game_over(self, frame, score):
        self._scrim(frame, 0.55)
        cv2.rectangle(frame, (350, 210), (930, 500), (25, 20, 18), -1)
        cv2.rectangle(frame, (350, 210), (930, 500), (0, 220, 255), 3)
        self._text(frame, "GAME OVER", (455, 300), 1.8, (0, 70, 255), 5)
        self._text(frame, f"Pontuacao final: {score}", (455, 375), 1.0, (255, 255, 255), 3)
        self._text(frame, "Uma mao aberta joga de novo   R menu", (355, 435), 0.75, (210, 245, 255), 2)

    def _scrim(self, frame, alpha):
        overlay = np.zeros_like(frame)
        cv2.addWeighted(overlay, alpha, frame, 1.0 - alpha, 0, frame)

    def _text(self, frame, text, pos, scale, color, thickness):
        x, y = pos
        cv2.putText(frame, text, (x + 3, y + 3), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thickness + 2, cv2.LINE_AA)
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)

    def _text_plain(self, frame, text, pos, scale, color, thickness):
        cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)

    def _text_centered(self, frame, text, center_x, baseline_y, scale, color, thickness):
        size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
        x = int(center_x - size[0] / 2)
        self._text(frame, text, (x, baseline_y), scale, color, thickness)

    def _text_centered_plain(self, frame, text, center_x, baseline_y, scale, color, thickness):
        size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
        x = int(center_x - size[0] / 2)
        self._text_plain(frame, text, (x, baseline_y), scale, color, thickness)

    def _draw_button(self, frame, top_left, bottom_right, text):
        center = ((top_left[0] + bottom_right[0]) // 2, (top_left[1] + bottom_right[1]) // 2)
        size = (bottom_right[0] - top_left[0], bottom_right[1] - top_left[1])
        if self.wood_header is not None:
            self.sprites.draw(frame, self.wood_header, center, size, 0, 0.96)
        else:
            cv2.rectangle(frame, top_left, bottom_right, (0, 135, 190), -1)
            cv2.rectangle(frame, top_left, bottom_right, (255, 255, 255), 2)
        scale = 0.82
        thickness = 3
        text_size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
        x = top_left[0] + ((bottom_right[0] - top_left[0]) - text_size[0]) // 2
        y = top_left[1] + ((bottom_right[1] - top_left[1]) + text_size[1]) // 2
        self._text(frame, text, (x, y), scale, (255, 255, 255), thickness)
