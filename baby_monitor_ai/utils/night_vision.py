import cv2
import numpy as np

class NightVisionEnhancer:
    @staticmethod
    def enhance(frame):
        """
        Enhances low-light frames using Histogram Equalization on the Y (Luminance) channel.
        This prevents color distortion compared to equalizing independent RGB channels.
        """
        if frame is None:
            return None

        # Convert to YUV color space
        img_yuv = cv2.cvtColor(frame, cv2.COLOR_BGR2YUV)

        # Equalize the histogram of the Y channel
        img_yuv[:, :, 0] = cv2.equalizeHist(img_yuv[:, :, 0])

        # Convert back to BGR
        enhanced_frame = cv2.cvtColor(img_yuv, cv2.COLOR_YUV2BGR)
        
        return enhanced_frame

    @staticmethod
    def is_low_light(frame, threshold=50):
        """Checks if the average brightness is below a threshold."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        mean_brightness = np.mean(gray)
        return mean_brightness < threshold
