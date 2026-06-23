import cv2


class Camera:
    def __init__(self, width=1280, height=720, camera_index=0):
        self.width = width
        self.height = height
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, 60)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    def read(self):
        success, frame = self.cap.read()
        if not success:
            return None

        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (self.width, self.height))
        return frame

    def release(self):
        self.cap.release()
