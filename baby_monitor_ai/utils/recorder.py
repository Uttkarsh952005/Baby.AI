import cv2
import os
import threading
from datetime import datetime
from .logger import logger

class VideoRecorder:
    def __init__(self, output_dir="recordings"):
        self.output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), output_dir)
        os.makedirs(self.output_dir, exist_ok=True)
        self.is_recording = False
        self.video_writer = None
        self.filename = None
        self.lock = threading.Lock()

    def start_recording(self, frame_shape, fps=20.0):
        """Starts recording video."""
        with self.lock:
            if self.is_recording:
                return

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.filename = os.path.join(self.output_dir, f"alert_{timestamp}.avi")
            
            # Codec: XVID is widely supported for AVI
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            height, width = frame_shape[:2]
            
            try:
                self.video_writer = cv2.VideoWriter(self.filename, fourcc, fps, (width, height))
                self.is_recording = True
                logger.info(f"Started recording: {self.filename}")
            except Exception as e:
                logger.error(f"Failed to start recording: {e}")

    def write_frame(self, frame):
        """Writes a frame to the video file if recording."""
        with self.lock:
            if self.is_recording and self.video_writer:
                try:
                    self.video_writer.write(frame)
                except Exception as e:
                    logger.error(f"Error writing frame: {e}")

    def stop_recording(self):
        """Stops the recording and releases resources."""
        with self.lock:
            if not self.is_recording:
                return

            if self.video_writer:
                self.video_writer.release()
                self.video_writer = None
            
            self.is_recording = False
            logger.info(f"Stopped recording: {self.filename}")
