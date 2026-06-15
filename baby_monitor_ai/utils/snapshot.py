import cv2
import os
from datetime import datetime
from .logger import logger

class SnapshotTaker:
    def __init__(self, output_dir="snapshots"):
        self.output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), output_dir)
        os.makedirs(self.output_dir, exist_ok=True)

    def take_snapshot(self, frame, trigger_type="manual"):
        """Saves a snapshot of the current frame."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.output_dir, f"{trigger_type}_{timestamp}.jpg")
        
        try:
            cv2.imwrite(filename, frame)
            logger.info(f"Snapshot taken ({trigger_type}): {filename}")
            return filename
        except Exception as e:
            logger.error(f"Failed to take snapshot: {e}")
            return None
