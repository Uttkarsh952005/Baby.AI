from flask import Flask, Response, render_template_string
import threading
import cv2
import time
from ..utils.logger import logger

# Global frame buffer for the Flask app to access
outputFrame = None
lock = threading.Lock()

app = Flask(__name__)

@app.route("/")
def index():
    return render_template_string("""
        <html>
          <head>
            <title>Baby Monitor Stream</title>
            <style>
              body { background-color: #2b2b2b; color: white; font-family: sans-serif; text-align: center; }
              img { border: 5px solid #444; border-radius: 10px; margin-top: 20px; max-width: 90%; }
            </style>
          </head>
          <body>
            <h1>Live Baby Monitor</h1>
            <img src="{{ url_for('video_feed') }}">
          </body>
        </html>
    """)

def generate():
    global outputFrame, lock
    while True:
        with lock:
            if outputFrame is None:
                continue
            (flag, encodedImage) = cv2.imencode(".jpg", outputFrame)
            if not flag:
                continue
        
        yield(b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + 
              bytearray(encodedImage) + b'\r\n')
        time.sleep(0.05) # Limit stream FPS slightly to save bandwidth

@app.route("/video_feed")
def video_feed():
    return Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")

class WebStreamer:
    def __init__(self, host="0.0.0.0", port=5000):
        self.host = host
        self.port = port
        self.server_thread = None
        self.is_running = False

    def update_frame(self, frame):
        """Updates the global frame buffer."""
        global outputFrame, lock
        with lock:
            outputFrame = frame.copy()

    def start(self):
        """Starts the Flask server in a daemon thread."""
        if self.is_running:
            return
            
        self.server_thread = threading.Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        self.is_running = True
        logger.info(f"Web streaming started on http://{self.host}:{self.port}")

    def _run_server(self):
        # Disable Flask logging to console to keep it clean
        import logging
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.ERROR)
        
        try:
            app.run(host=self.host, port=self.port, debug=False, use_reloader=False)
        except Exception as e:
            logger.error(f"Web stream server failed: {e}")

    def stop(self):
        # Flask development server doesn't have a clean stop method usually, 
        # but since it's a daemon thread, it will die with the main process.
        self.is_running = False
        logger.info("Web streaming stopped (logic only).")
