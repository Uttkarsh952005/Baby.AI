import sys
import os

# Ensure the detected package path is correct
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from baby_monitor_ai.main import main

if __name__ == "__main__":
    main()
