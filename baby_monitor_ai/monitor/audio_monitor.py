import threading
import time
from .cry_detector import CryDetector
from ..alerts.sms_alert import SMSAlert
from ..utils.logger import logger

class AudioMonitor:
    def __init__(self, status_queue, sms_alert):
        self.status_queue = status_queue
        self.sms_alert = sms_alert
        self.cry_detector = CryDetector()
        self.is_running = False
        self.monitor_thread = None
        self.cry_sensitivity = 50
        self.alerts_enabled = True

    def start(self):
        if self.is_running:
            return
        
        self.cry_detector.start()
        self.is_running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Audio Monitor thread started.")

    def stop(self):
        self.is_running = False
        self.cry_detector.stop()
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        logger.info("Audio Monitor thread stopped.")

    def set_sensitivity(self, value):
        self.cry_sensitivity = value

    def _monitor_loop(self):
        last_alert_time = 0
        ALERT_COOLDOWN = 60  # Seconds between SMS alerts

        while self.is_running:
            try:
                is_crying = self.cry_detector.process_audio(sensitivity=self.cry_sensitivity)
                
                if is_crying:
                    # Update GUI Status
                    self.status_queue.put({
                        "type": "CRY",
                        "priority": 1, # High priority
                        "message": "Crying detected",
                        "color": "RED"
                    })
                    
                    # Send SMS if cooldown passed
                    current_time = time.time()
                    if self.alerts_enabled and (current_time - last_alert_time > ALERT_COOLDOWN):
                        self.sms_alert.send_alert("Alert: Crying detected!")
                        last_alert_time = current_time
                        
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error in audio monitor loop: {e}")
                time.sleep(1)
