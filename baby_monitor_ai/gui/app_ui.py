import customtkinter as ctk
import cv2
from PIL import Image
import time
import threading
import datetime
# from .icons import Icons # Placeholder if we had icons
from ..utils.logger import logger

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class BabyMonitorUI(ctk.CTk):
    def __init__(self, video_monitor, audio_monitor, frame_queue, status_queue):
        super().__init__()

        self.video_monitor = video_monitor
        self.audio_monitor = audio_monitor
        self.frame_queue = frame_queue
        self.status_queue = status_queue

        # Window Setup
        self.title("Smart Baby Monitor")
        self.geometry("1100x700")
        self.resizable(False, False)

        # State
        self.monitoring_active = False
        self.current_status = {"type": "SAFE", "message": "System Ready", "color": "GRAY"}
        
        # UI Layout
        self._setup_ui()
        
        # Update Loop
        self.after(100, self._update_loop)

    def _setup_ui(self):
        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0) # Top Bar
        self.grid_rowconfigure(1, weight=1) # Main Content
        self.grid_rowconfigure(2, weight=0) # Controls

        # --- TOP BAR ---
        self.top_bar = ctk.CTkFrame(self, height=60, corner_radius=0)
        self.top_bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0, pady=0)
        
        self.title_label = ctk.CTkLabel(self.top_bar, text="Smart Baby Monitor", font=("Roboto", 24, "bold"))
        self.title_label.pack(side="left", padx=20, pady=10)

        self.clock_label = ctk.CTkLabel(self.top_bar, text="00:00:00", font=("Roboto", 18))
        self.clock_label.pack(side="right", padx=20)

        # --- MAIN CONTENT ---
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=2) # Video
        self.main_frame.grid_columnconfigure(1, weight=1) # Status

        # Video Feed Area
        self.video_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="#1a1a1a")
        self.video_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        self.video_label = ctk.CTkLabel(self.video_frame, text="Camera Offline", font=("Roboto", 16))
        self.video_label.place(relx=0.5, rely=0.5, anchor="center")

        # Status Area
        self.status_panel = ctk.CTkFrame(self.main_frame, corner_radius=15)
        self.status_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        self.status_card = ctk.CTkFrame(self.status_panel, corner_radius=15, fg_color="#2B2B2B")
        self.status_card.pack(fill="x", padx=20, pady=20)
        
        self.status_title = ctk.CTkLabel(self.status_card, text="Status", font=("Roboto", 20, "bold"))
        self.status_title.pack(pady=(20, 5))
        
        self.status_message = ctk.CTkLabel(self.status_card, text="System Ready", font=("Roboto", 16),wraplength=250)
        self.status_message.pack(pady=(0, 20))

        # Alert Badges
        self.alerts_frame = ctk.CTkFrame(self.status_panel, fg_color="transparent")
        self.alerts_frame.pack(fill="both", expand=True, padx=20)
        
        self.rec_badge = self._create_badge(self.alerts_frame, "● REC", "red")
        self.rec_badge.pack(pady=5, fill="x")
        self.rec_badge.pack_forget() # Hide initially

        # --- CONTROL PANEL ---
        self.controls_frame = ctk.CTkFrame(self, height=120, corner_radius=0)
        self.controls_frame.grid(row=2, column=0, columnspan=2, sticky="ew")

        # Buttons
        self.btn_start = ctk.CTkButton(self.controls_frame, text="Start Monitoring", command=self.toggle_monitoring,
                                       font=("Roboto", 14, "bold"), fg_color="#2CC985", hover_color="#229A65")
        self.btn_start.pack(side="left", padx=20, pady=20)

        self.btn_night_vision = ctk.CTkButton(self.controls_frame, text="Night Vision: OFF", command=self.toggle_night_vision,
                                              font=("Roboto", 12))
        self.btn_night_vision.pack(side="left", padx=10)

        # Switches
        self.switch_sms = ctk.CTkSwitch(self.controls_frame, text="SMS Alerts", command=self.toggle_sms)
        self.switch_sms.pack(side="right", padx=20)
        self.switch_sms.select()

        # Sleep Detection Switch (Dynamic)
        if hasattr(self.video_monitor.sleep_detector, 'is_available') and not self.video_monitor.sleep_detector.is_available:
            self.switch_sleep = ctk.CTkSwitch(self.controls_frame, text="Sleep Det. (N/A)", state="disabled")
            # Update status to warn user
            self._update_status_card("GRAY", "Sleep Detection Unavailable (Python 3.13)")
        else:
            self.switch_sleep = ctk.CTkSwitch(self.controls_frame, text="Sleep Detection", command=self.toggle_sleep)
            self.switch_sleep.select()
            
        self.switch_sleep.pack(side="right", padx=10)

        self.switch_stream = ctk.CTkSwitch(self.controls_frame, text="Web Stream", command=self.toggle_stream)
        self.switch_stream.pack(side="right", padx=10)

        # Sliders
        self.slider_frame = ctk.CTkFrame(self.controls_frame, fg_color="transparent")
        self.slider_frame.pack(side="left", padx=30)

        ctk.CTkLabel(self.slider_frame, text="Motion Sens.").grid(row=0, column=0, padx=5)
        self.slider_motion = ctk.CTkSlider(self.slider_frame, from_=0, to=100, command=self.update_sensitivity)
        self.slider_motion.set(50)
        self.slider_motion.grid(row=0, column=1, padx=5)

        ctk.CTkLabel(self.slider_frame, text="Cry Sens.").grid(row=1, column=0, padx=5)
        self.slider_cry = ctk.CTkSlider(self.slider_frame, from_=0, to=100, command=self.update_sensitivity)
        self.slider_cry.set(50)
        self.slider_cry.grid(row=1, column=1, padx=5)

    def _create_badge(self, parent, text, color):
        badge = ctk.CTkLabel(parent, text=text, fg_color=color, corner_radius=10, 
                             font=("Roboto", 12, "bold"), text_color="white", height=30)
        return badge

    def toggle_monitoring(self):
        if not self.monitoring_active:
            self.video_monitor.start()
            self.audio_monitor.start()
            self.monitoring_active = True
            self.btn_start.configure(text="Stop Monitoring", fg_color="#C92C2C", hover_color="#9A2222")
            self.video_label.configure(text="Starting feed...")
            logger.info("Monitoring started from GUI.")
        else:
            self.video_monitor.stop()
            self.audio_monitor.stop()
            self.monitoring_active = False
            self.btn_start.configure(text="Start Monitoring", fg_color="#2CC985", hover_color="#229A65")
            self.video_label.configure(text="Monitoring Stopped", image="")
            self.rec_badge.pack_forget()
            self._update_status_card("GRAY", "System Paused")
            logger.info("Monitoring stopped from GUI.")

    def toggle_sleep(self):
        enabled = bool(self.switch_sleep.get())
        if self.video_monitor.sleep_detector.is_available:
            self.video_monitor.sleep_detector.enabled = enabled
            logger.info(f"Sleep Detection set to: {enabled}")

    def toggle_night_vision(self):
        state = self.video_monitor.toggle_night_vision()
        text = "Night Vision: ON" if state else "Night Vision: OFF"
        color = "#3B8ED0" if state else "#1f6aa5" # Default blue-ish
        self.btn_night_vision.configure(text=text)

    def toggle_sms(self):
        enabled = bool(self.switch_sms.get())
        self.video_monitor.alerts_enabled = enabled
        self.audio_monitor.alerts_enabled = enabled
        logger.info(f"SMS Alerts set to: {enabled}")

    def toggle_stream(self):
        enabled = bool(self.switch_stream.get())
        if enabled:
            self.video_monitor.web_streamer.start()
        else:
            self.video_monitor.web_streamer.stop()

    def update_sensitivity(self, _):
        self.video_monitor.set_motion_sensitivity(self.slider_motion.get())
        self.audio_monitor.set_sensitivity(self.slider_cry.get())

    def _update_status_card(self, color_name, message):
        # Map color names to hex
        colors = {
            "RED": "#C92C2C",
            "YELLOW": "#D4AC0D",
            "GREEN": "#2CC985",
            "GRAY": "#2B2B2B"
        }
        hex_color = colors.get(color_name, "#2B2B2B")
        self.status_card.configure(fg_color=hex_color)
        self.status_message.configure(text=message)
        
        # Update Title based on color
        titles = {
            "RED": "Baby Needs Attention",
            "YELLOW": "Monitoring Activity",
            "GREEN": "Baby is Safe",
            "GRAY": "Status"
        }
        self.status_title.configure(text=titles.get(color_name, "Status"))

    def _update_loop(self):
        # 1. Update Clock
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.clock_label.configure(text=now)

        # 2. Update Video Frame
        if not self.frame_queue.empty():
            frame = self.frame_queue.get()
            
            # Convert frame for CTk
            # Resize logic to fit the frame container
            # Get current size of container
            w = self.video_frame.winfo_width()
            h = self.video_frame.winfo_height()
            
            if w > 10 and h > 10: # ensure valid size
                # Maintain aspect ratio
                ih, iw, _ = frame.shape
                aspect_ratio = iw / ih
                
                target_w = w
                target_h = int(w / aspect_ratio)
                
                if target_h > h:
                    target_h = h
                    target_w = int(h * aspect_ratio)
                    
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb)
                ctk_img = ctk.CTkImage(light_image=frame_pil, dark_image=frame_pil, size=(target_w, target_h))
                
                self.video_label.configure(image=ctk_img, text="")
        
        # 3. Update Status
        if not self.status_queue.empty():
            status_event = self.status_queue.get()
            # self.current_status update logic could be more complex (filtering old events), 
            # but taking the latest is okay for now given high update rate
            self._update_status_card(status_event.get("color", "GREEN"), status_event.get("message", ""))

        # 4. Recording Badge Logic
        # Simplification: Check recorder state directly
        if self.video_monitor.recorder.is_recording:
            self.rec_badge.pack(pady=5, fill="x")
        else:
            self.rec_badge.pack_forget()

        self.after(30, self._update_loop)

