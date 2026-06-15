import cv2
import mediapipe as mp
import numpy as np
from ..utils.logger import logger

class SleepPositionDetector:
    def __init__(self):
        self.mp_pose = None
        self.pose = None
        self.enabled = False
        self.is_available = False
        
        try:
            self.mp_pose = mp.solutions.pose
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=1,
                smooth_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.enabled = True
            self.is_available = True
        except AttributeError:
            logger.warning("MediaPipe 'solutions' not found. Sleep Detection disabled (Python 3.13+ issue).")
        except Exception as e:
            logger.error(f"Failed to initialize MediaPipe Pose: {e}")

    def detect(self, frame):
        """
        Detects if the baby is in an unsafe sleeping position.
        Returns:
            - unsafe_detected (bool)
            - landmarks (object)
        """
        if not self.is_available or not self.enabled or frame is None:
            return False, None
            
        try:
            # MediaPipe requires RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.pose.process(frame_rgb)

            if not results.pose_landmarks:
                return False, None

            landmarks = results.pose_landmarks.landmark

            # Safe vs Unsafe Logic
            
            # Get key landmarks
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]

            # Check visibility
            shoulders_visible = (left_shoulder.visibility > 0.5 and right_shoulder.visibility > 0.5)
            nose_visible = nose.visibility > 0.5

            unsafe_detected = False
            
            if shoulders_visible and not nose_visible:
                unsafe_detected = True
                
            return unsafe_detected, results.pose_landmarks
            
        except Exception as e:
            logger.error(f"Error in sleep detection: {e}")
            return False, None
