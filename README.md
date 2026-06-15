# AI Smart Baby Monitor

An intelligent, Python-based AI baby monitoring system that provides real-time video and audio analysis. The application features a live dashboard, crying detection, safe sleep position monitoring, software-enhanced night vision, and customizable SMS alerts via Twilio to ensure your baby's safety.

## 1. Installation

### Prerequisites
- Python 3.10 or higher
- Webcam
- Microphone

### Install Dependencies
Open a terminal in the project folder (`Baby.AI`) and run:

```bash
pip install -r baby_monitor_ai/requirements.txt
```

*Note: If you have issues with `pyaudio` on Windows, you may need to install it via `pipwin` or download a wheel manually.*

## 2. Configuration (Optional)

### Twilio SMS Alerts
To enable SMS alerts, you need to set environment variables. You can do this in your terminal before running the app.

**Windows PowerShell:**
```powershell
$env:TWILIO_ACCOUNT_SID="your_sid_here"
$env:TWILIO_AUTH_TOKEN="your_token_here"
$env:TWILIO_PHONE_NUMBER="+1234567890"  # Your Twilio Number
$env:USER_PHONE_NUMBER="+1987654321"    # Your Personal Number
```

**Command Prompt (cmd):**
```cmd
set TWILIO_ACCOUNT_SID=your_sid_here
set TWILIO_AUTH_TOKEN=your_token_here
set TWILIO_PHONE_NUMBER=+1234567890
set USER_PHONE_NUMBER=+1987654321
```

If these are not set, the app will simply log an error and disable SMS features, but will continue to work.

## 3. Running the Application

To start the Baby Monitor, run the `run.py` script from the root directory:

```bash
python run.py
```

## 4. Features Guide

-   **Dashboard**: Shows live video and health status.
-   **Status Card**:
    -   **Green**: Safe.
    -   **Yellow**: Motion or valid face missing.
    -   **Red**: Crying or Unsafe Sleep Position detected.
-   **Controls**:
    -   **Start/Stop**: Activates camera and mic.
    -   **Night Vision**: Software-enhanced contrast for low light.
    -   **SMS / Stream Toggles**: Enable/Disable features on the fly.
    -   **Sensitivity Sliders**: Adjust how easily motion or crying triggers alerts.
-   **Web Stream**:
    -   If enabled, view the feed at `http://localhost:5000` or your local IP.

## 5. Troubleshooting
-   **No Camera**: Ensure no other app is using the webcam.
-   **Audio Error**: Ensure microphone is connected and accessible.
-   **Import Errors**: Run the app using `python run.py` (not inside the subfolder) to ensure package resolution works.
