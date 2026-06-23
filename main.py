import cv2
import threading
import time

from vision.camera import Camera
from engine.game_engine import GameEngine
from render.renderer import Renderer
from render.sprite_loader import SpriteLoader
from sound.sound_manager import SoundManager


WIDTH = 1280
HEIGHT = 720
WINDOW_NAME = "Fruit Ninja CV Deluxe"


def main():
    target_dt = 1.0 / 60.0
    camera = Camera(WIDTH, HEIGHT)
    sprite_loader = SpriteLoader("assets")
    engine = GameEngine(WIDTH, HEIGHT, sprite_loader, None)
    renderer = Renderer(WIDTH, HEIGHT, sprite_loader)
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    hand_tracker = None
    loading = {"hand_tracker": None, "sound_manager": None}

    def load_hand_tracker():
        from vision.hand_tracker import HandTracker

        loading["hand_tracker"] = HandTracker(WIDTH, HEIGHT, process_width=480)

    def load_sound_manager():
        sound_manager = SoundManager("assets/sound")
        sound_manager.start_music()
        loading["sound_manager"] = sound_manager
        engine.sound_manager = sound_manager

    threading.Thread(target=load_hand_tracker, daemon=True).start()
    threading.Thread(target=load_sound_manager, daemon=True).start()

    trail = []
    last_time = time.perf_counter()
    last_gesture_start_time = 0
    one_open_hand_since = None
    two_closed_hands_since = None

    while True:
        frame_start = time.perf_counter()
        now = time.time()
        dt = min(0.033, frame_start - last_time)
        last_time = frame_start

        frame = camera.read()

        if frame is None:
            print("Erro ao acessar a webcam.")
            break

        if hand_tracker is None and loading["hand_tracker"] is not None:
            hand_tracker = loading["hand_tracker"]

        if hand_tracker is not None:
            finger_position, open_hands, closed_hands = hand_tracker.detect(frame)
        else:
            finger_position, open_hands, closed_hands = None, 0, 0

        if closed_hands >= 2 and engine.state in (GameEngine.MENU, GameEngine.RESULTS, GameEngine.SOLO_RESULTS):
            if two_closed_hands_since is None:
                two_closed_hands_since = now
            elif now - two_closed_hands_since > 1.2:
                break
        else:
            two_closed_hands_since = None

        can_start = engine.can_start_from_gesture() and now - engine.menu_entered_at > 0.8
        start_gesture_detected = open_hands >= 1 or (finger_position is not None and closed_hands < 2)
        if start_gesture_detected and can_start:
            if one_open_hand_since is None:
                one_open_hand_since = now
        else:
            one_open_hand_since = None

        if one_open_hand_since is not None and now - one_open_hand_since > 0.35:
            if now - last_gesture_start_time > 1.2:
                engine.start()
                trail.clear()
                last_gesture_start_time = now
                one_open_hand_since = None

        if finger_position:
            trail.append(finger_position)
            if len(trail) > 8:
                trail.pop(0)
        else:
            trail.clear()

        engine.update(trail[-4:], dt)
        renderer.draw_scene(frame, engine, trail, finger_position)

        cv2.imshow(WINDOW_NAME, frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if key == ord("m"):
            engine.go_to_menu()
            trail.clear()

        if key == ord("s") and engine.can_start_from_gesture():
            engine.start()
            trail.clear()

        if key == ord("r"):
            engine.go_to_menu()
            trail.clear()

        if key == ord("t") and engine.state in (GameEngine.MENU, GameEngine.RESULTS, GameEngine.SOLO_RESULTS):
            engine.toggle_mode()
            if engine.sound_manager:
                engine.sound_manager.play("ui")

        elapsed = time.perf_counter() - frame_start
        if elapsed < target_dt:
            time.sleep(target_dt - elapsed)

    if hand_tracker is not None:
        hand_tracker.close()
    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
