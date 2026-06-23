import cv2


class HUD:
    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height

    def draw_background_overlay(self, frame):
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.width, self.height), (0, 0, 0), -1)
        return cv2.addWeighted(overlay, 0.15, frame, 0.85, 0)

    def draw_finger(self, frame, finger_position, trail):
        if finger_position:
            cv2.circle(frame, finger_position, 15, (255, 255, 255), -1)
            cv2.circle(frame, finger_position, 22, (0, 255, 255), 3)

        for i in range(1, len(trail)):
            cv2.line(frame, trail[i - 1], trail[i], (0, 255, 255), 5)

    def draw_game(self, frame, engine):
        for obj in engine.objects:
            obj.draw(frame)

        cv2.putText(frame, f"SCORE: {engine.score}", (30, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        cv2.putText(frame, f"LIVES: {engine.lives}", (30, 105),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        cv2.putText(frame, f"TIME: {engine.remaining_time()}s", (30, 155),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        cv2.putText(frame, "Use o dedo indicador para cortar as frutas", (390, 55),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

        cv2.putText(frame, "Q: sair | R: reiniciar", (390, 95),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    def draw_game_over(self, frame, score):
        cv2.rectangle(frame, (330, 210), (950, 500), (0, 0, 0), -1)
        cv2.rectangle(frame, (330, 210), (950, 500), (255, 255, 255), 4)

        cv2.putText(frame, "GAME OVER", (450, 300),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 5)

        cv2.putText(frame, f"Pontuacao final: {score}", (450, 370),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

        cv2.putText(frame, "Pressione R para jogar novamente", (420, 430),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
