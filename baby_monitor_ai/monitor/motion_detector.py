import cv2
import numpy as np
from ..utils.logger import logger

class MotionDetector:
    def __init__(self, accum_weight=0.5):
        self.accum_weight = accum_weight
        self.bg_model = None
        self.motion_detected = False

    def update(self, frame, sensitivity=50):
        """
        Updates the background model and checks for motion.
        
        Args:
            frame: Current video frame
            sensitivity: Threshold for motion detection (lower = more sensitive)
            
        Returns:
            - motion_detected (bool)
            - bounding_rects (list): List of (x, y, w, h) tuples
        """
        if frame is None:
            return False, []

        # Convert to grayscale and blur to remove noise
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (7, 7), 0)

        if self.bg_model is None:
            self.bg_model = gray.copy().astype("float")
            return False, []

        # Accumulate the weighted average between the current frame and previous frames
        cv2.accumulateWeighted(gray, self.bg_model, self.accum_weight)
        
        # Compute difference between current frame and background
        diff = cv2.absdiff(gray, cv2.convertScaleAbs(self.bg_model))

        # Threshold the difference image
        # Sensitivity map: 0-100slider -> threshold 5-50 roughly?
        # User UI has "Motion Sensitivity". Let's map high sensitivity to low threshold.
        # sensitivity input assumed 0-100.
        # High sensitivity (100) -> Low Threshold (e.g., 5)
        # Low sensitivity (0) -> High Threshold (e.g., 100)
        thresh_val = max(5, 100 - sensitivity)
        
        thresh = cv2.threshold(diff, thresh_val, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)

        # Find contours
        contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        bounding_rects = []
        self.motion_detected = False

        min_area = 500 * (100 / (sensitivity + 1)) # Adjust min area based on sens too? Or kept static.
        min_area = max(200, min_area) # Clamp

        for c in contours:
            if cv2.contourArea(c) < min_area:
                continue
            self.motion_detected = True
            (x, y, w, h) = cv2.boundingRect(c)
            bounding_rects.append((x, y, w, h))

        return self.motion_detected, bounding_rects
