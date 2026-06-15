import cv2
import time

def test_camera(index, backend_name, backend_monitor):
    print(f"Testing Camera Index {index} with {backend_name}...")
    cap = cv2.VideoCapture(index, backend_monitor)
    
    if not cap.isOpened():
        print(f"FAILED: Could not open camera {index} with {backend_name}")
        return False
    
    ret, frame = cap.read()
    if ret:
        print(f"SUCCESS: Read frame from camera {index} with {backend_name}. Resolution: {frame.shape}")
        cv2.imwrite(f"camera_test_{index}_{backend_name}.jpg", frame)
    else:
        print(f"FAILED: Opened but could not read frame from camera {index}")
    
    cap.release()
    return ret

print("--- Starting Camera Diagnostic ---")

# Standard Auto
test_camera(0, "CAP_ANY (Default)", cv2.CAP_ANY)

# Windows DirectShow (often fixes issues on Windows)
test_camera(0, "CAP_DSHOW", cv2.CAP_DSHOW)

# Index 1 just in case
test_camera(1, "CAP_DSHOW (Index 1)", cv2.CAP_DSHOW)

print("--- Diagnostic Complete ---")
