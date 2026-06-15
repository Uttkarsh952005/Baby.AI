import numpy as np
import sounddevice as sd
import queue
from ..utils.logger import logger

class CryDetector:
    def __init__(self, sample_rate=44100, chunk_size=1024):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.audio_queue = queue.Queue()
        self.is_running = False
        self.stream = None
        
        # Logic for sustained crying
        self.cry_frames = 0
        self.CRY_SUSTAIN_THRESHOLD = 10  # Number of consecutive loud chunks to count as a cry
    
    def audio_callback(self, indata, frames, time, status):
        if status:
            logger.warning(f"Audio status: {status}")
        self.audio_queue.put(indata.copy())

    def start(self):
        try:
            self.stream = sd.InputStream(
                callback=self.audio_callback,
                channels=1,
                samplerate=self.sample_rate,
                blocksize=self.chunk_size
            )
            self.stream.start()
            self.is_running = True
            logger.info("Audio monitoring started.")
        except Exception as e:
            logger.error(f"Failed to start microphone: {e}")

    def stop(self):
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.is_running = False
            logger.info("Audio monitoring stopped.")

    def process_audio(self, sensitivity=50):
        """
        Process the latest audio chunks to detect crying.
        Sensitivity (0-100) adjusts the amplitude threshold.
        
        Returns:
            - is_crying (bool)
        """
        if not self.is_running:
            return False

        # Map sensitivity (0-100) to Amplitude Threshold (High to Low)
        # Low sensitivity -> Need very loud sound (Threshold 0.1)
        # High sensitivity -> Quiet sounds trigger (Threshold 0.01)
        # Linear interp for simplicity: 
        # Sens 0 -> 0.15
        # Sens 100 -> 0.01
        threshold = 0.15 - (sensitivity / 100 * 0.14)

        try:
            # clear queue to get latest
            has_data = False
            while not self.audio_queue.empty():
                data = self.audio_queue.get_nowait()
                has_data = True
                
                # Calculate RMS amplitude
                rms = np.sqrt(np.mean(data**2))
                
                if rms > threshold:
                    self.cry_frames += 1
                else:
                    self.cry_frames = max(0, self.cry_frames - 1)
            
            if self.cry_frames > self.CRY_SUSTAIN_THRESHOLD:
                return True
                
        except queue.Empty:
            pass
            
        return False
