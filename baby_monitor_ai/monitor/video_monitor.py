import cv2
import threading
import time
import numpy as np
from ..utils.logger import logger
from ..utils.recorder import VideoRecorder
from ..utils.snapshot import SnapshotTaker
from ..utils.night_vision import NightVisionEnhancer
from .face_detector import FaceDetector
from .motion_detector import MotionDetector
from .sleep_position_detector import SleepPositionDetector

class VideoMonitor:
    def __init__(self, frame_queue, status_queue, sms_alert, web_streamer):
        self.frame_queue = frame_queue
        self.status_queue = status_queue
        self.sms_alert = sms_alert
        self.web_streamer = web_streamer

        # Detectors
        self.face_detector = FaceDetector()
        self.motion_detector = MotionDetector()
        self.sleep_detector = SleepPositionDetector()
        
        # Utilities
        self.recorder = VideoRecorder()
        self.snapshot_taker = SnapshotTaker()
        
        # State
        self.cap = None
        self.is_running = False
        self.monitor_thread = None
        self.night_vision_enabled = False
        self.motion_sensitivity = 50
        self.alerts_enabled = True
        
        # Alert Cooldowns using simple timestamps
        self.last_sms_time = 0
        self.SMS_COOLDOWN = 60 
        
        # Recording logic
        self.recording_trigger_time = 0
        self.RECORDING_DURATION_AFTER_EVENT = 10 

    def start(self):
        if self.is_running:
            return

        # Try default index with DirectShow (better for Windows)
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        if not self.cap.isOpened():
             # Fallback to standard
            logger.warning("CAP_DSHOW failed, trying default backend...")
            self.cap = cv2.VideoCapture(0)
            
        if not self.cap.isOpened():
            logger.error("Could not open video source.")
            return

        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Video Monitor thread started.")

    def stop(self):
        self.is_running = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        
        self.recorder.stop_recording()
        
        if self.cap:
            self.cap.release()
        
        logger.info("Video Monitor thread stopped.")

    def toggle_night_vision(self):
        self.night_vision_enabled = not self.night_vision_enabled
        logger.info(f"Night vision toggled: {self.night_vision_enabled}")
        return self.night_vision_enabled

    def set_motion_sensitivity(self, value):
        self.motion_sensitivity = value

    def _monitor_loop(self):
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                logger.warning("Failed to read frame")
                time.sleep(0.5)
                continue

            # 1. Pipeline: Night Vision
            if self.night_vision_enabled:
                frame = NightVisionEnhancer.enhance(frame)

            # Copy frame for drawing
            display_frame = frame.copy()
            
            current_status = None # (Priority, Type, Message, Color)
            events_detected = []

            # 2. Pipeline: Face Detection
            face_found, faces, face_missing_alert = self.face_detector.detect(frame)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            if face_missing_alert:
                events_detected.append("FACE_MISSING")
                # Priority 3
                if current_status is None or current_status[0] > 3:
                    current_status = (3, "FACE", "Face temporarily not visible", "YELLOW")

            # 3. Pipeline: Sleep Position
            # Only run if face/body is detected or just always run? keeping it simple: always run
            unsafe_sleep = False
            if self.sleep_detector.is_available:
                unsafe_sleep, landmarks = self.sleep_detector.detect(frame)
            
            if unsafe_sleep:
                events_detected.append("UNSAFE_SLEEP")
                # Priority 2
                if current_status is None or current_status[0] > 2:
                    current_status = (2, "SLEEP", "Unsafe sleep position detected", "RED")
                    cv2.putText(display_frame, "UNSAFE POSITION", (10, 50), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

            # 4. Pipeline: Motion Detection
            is_motion, motion_rects = self.motion_detector.update(frame, self.motion_sensitivity)
            if is_motion:
                events_detected.append("MOTION")
                for (x, y, w, h) in motion_rects:
                    cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 255), 1)
                
                # Priority 4
                if current_status is None or current_status[0] > 4:
                    current_status = (4, "MOTION", "Motion detected", "YELLOW")

            # Default Status
            if current_status is None:
                current_status = (5, "SAFE", "Everything looks good", "GREEN")

            # Send highest priority status to GUI
            self.status_queue.put({
                "type": current_status[1],
                "priority": current_status[0],
                "message": current_status[2],
                "color": current_status[3]
            })

            # 5. Pipeline: Recording & Alerts
            any_risk = "UNSAFE_SLEEP" in events_detected or "FACE_MISSING" in events_detected or "MOTION" in events_detected
            
            if any_risk:
                self.recording_trigger_time = time.time()
                # Start recording if not already
                if not self.recorder.is_recording:
                    self.recorder.start_recording(frame.shape)

                # Snapshot logic for high risks
                if "UNSAFE_SLEEP" in events_detected:
                    self.snapshot_taker.take_snapshot(display_frame, "unsafe_sleep")
                    # Send SMS
                    if self.alerts_enabled and (time.time() - self.last_sms_time > self.SMS_COOLDOWN):
                        self.sms_alert.send_alert("Alert: Unsafe sleep position detected!")
                        self.last_sms_time = time.time()

            # Stop recording logic
            if self.recorder.is_recording:
                self.recorder.write_frame(display_frame)
                if time.time() - self.recording_trigger_time > self.RECORDING_DURATION_AFTER_EVENT:
                    self.recorder.stop_recording()

            # 6. Pipeline: Web Stream
            self.web_streamer.update_frame(display_frame)

            # 7. Pipeline: Send to GUI
            if not self.frame_queue.full():
                self.frame_queue.put(display_frame)
            
            # Throttle loop to ~20-30 FPS
            time.sleep(0.03)
