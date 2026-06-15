import mediapipe as mp
import importlib
import sys

print(f"Python Version: {sys.version}")
print(f"MediaPipe Version: {mp.__version__}")

print("\n--- Dir(mediapipe) ---")
print(dir(mp))

try:
    import mediapipe.python.solutions as solutions
    print("\n--- mediapipe.python.solutions found via direct import ---")
    print(dir(solutions))
except ImportError as e:
    print(f"\n--- mediapipe.python.solutions import failed: {e} ---")

try:
    print("\n--- mp.solutions ---")
    print(mp.solutions)
except AttributeError as e:
    print(f"mp.solutions failed: {e}")

print("\nSuccesfully finished exploration.")
