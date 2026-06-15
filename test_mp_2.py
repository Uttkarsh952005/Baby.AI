import mediapipe as mp
try:
    import mediapipe.python.solutions
    print("Direct import of mediapipe.python.solutions worked.")
    print(dir(mp.solutions))
except ImportError as e:
    print(f"Import failed: {e}")
