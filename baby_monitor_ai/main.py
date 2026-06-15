import queue
import threading
import sys
import os

from .monitor.video_monitor import VideoMonitor
from .monitor.audio_monitor import AudioMonitor
from .alerts.sms_alert import SMSAlert
from .streaming.web_stream import WebStreamer
from .gui.app_ui import BabyMonitorUI
from .utils.logger import logger

def main():
    logger.info("Starting Baby Monitor Application...")

    # Shared Queues
    # maxsize=1 to prevent lag, we only want the latest frame
    frame_queue = queue.Queue(maxsize=1) 
    status_queue = queue.Queue()

    # Modules
    sms_alert = SMSAlert()
    web_streamer = WebStreamer()
    
    video_monitor = VideoMonitor(frame_queue, status_queue, sms_alert, web_streamer)
    audio_monitor = AudioMonitor(status_queue, sms_alert)

    # UI
    # Note: CTk must be in the main thread
    app = BabyMonitorUI(video_monitor, audio_monitor, frame_queue, status_queue)

    try:
        app.mainloop()
    except KeyboardInterrupt:
        logger.info("Application interrupted.")
    finally:
        logger.info("Shutting down...")
        video_monitor.stop()
        audio_monitor.stop()
        web_streamer.stop()

if __name__ == "__main__":
    main()
