import cv2
import time
import os
from ..utils.logger import logger

class FaceDetector:
    def __init__(self):
        # Load the pre-trained Haar Cascade classifier for face detection
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        if self.face_cascade.empty():
            logger.error("Failed to load Haar Cascade XML file.")
            raise IOError("Haar Cascade XML file not found.")

        self.last_face_time = time.time()
        self.FACE_TIMEOUT_THRESHOLD = 15  # Seconds

    def detect(self, frame):
        """
        Detects faces in the frame.
        Returns:
            - found (bool): True if face is found
            - faces (list): List of bounding boxes (x, y, w, h)
            - alert (bool): True if face has been missing for > 15 seconds
        """
        if frame is None:
            return False, [], False

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )

        found = len(faces) > 0
        
        if found:
            self.last_face_time = time.time()
            return True, faces, False
        else:
            # Check if face has been missing for too long
            if time.time() - self.last_face_time > self.FACE_TIMEOUT_THRESHOLD:
                return False, [], True
            return False, [], False
