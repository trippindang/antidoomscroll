# ANTIDOOMSCROLL

A lightweight Windows desktop app that uses your webcam to detect when you look down for too long (e.g., doomscrolling on your phone while studying) and alerts you to get back to work.

## Features
- **Webcam Posture Detection:** Tracks your face position locally using OpenCV (nothing is recorded or sent to any server).
- **Locked 10s Delay:** Prevents instant false alarms when you glance down briefly.
- **Hair/Hand Tolerance:** Temporarily pauses detection (`FACE COVERED`) if your hand blocks the camera briefly.
- **External Webcam Support:** Dropdown selector (`Camera 0`, `Camera 1`, etc.) to switch between built-in and external webcams.
- **Posture Calibration:** One-click posture calibration and adjustable drop threshold line.
- **Visual + Audio Alert:** Red overlay warning and beep sound when you stay looking down past 10 seconds.

## Download & Run (Windows `.exe`)
1. Go to the **Releases** section on the right side of this repository.
2. Download **`antidoomscroll-windows.zip`** from the latest release.
3. Extract the entire ZIP file to a folder.
4. Open the extracted folder and run **`antidoomscroll.exe`**.

> **Note about Windows SmartScreen:**  
> Because this is a personal open-source project built without a paid Code Signing Certificate, Windows Defender SmartScreen may show a *"Windows protected your PC"* warning. Click **More info** -> **Run anyway**.

## How to Use
1. Wait for the welcome screen to fade into the permission prompt.
2. Click **yes** to allow webcam access.
3. Select your webcam from the **camera source** dropdown if you use an external camera.
4. Sit upright in your normal study posture and click **calibrate posture**.
5. Adjust the **calibration threshold (drop px)** slider if needed (the yellow line shows the trigger limit).
6. If you look down below the line for **10 seconds straight**, the alert will trigger.

## Run from Source
If you prefer running the Python script directly instead of the `.exe`:

```bash
pip install opencv-python pillow
python main.py
