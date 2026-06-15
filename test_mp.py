import mediapipe as mp
print(dir(mp))
try:
    print(mp.solutions)
    print("MediaPipe solutions found.")
except AttributeError:
    print("MediaPipe solutions NOT found.")
