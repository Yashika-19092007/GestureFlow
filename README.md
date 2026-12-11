# GestureFlow

A lightweight, offline-first hand gesture recognition and desktop automation controller built with Python, OpenCV, MediaPipe Tasks, and PyAutoGUI. GestureFlow translates real-time webcam hand landmarks into smooth cursor movement, clicks, media playback controls, short-form video scrolling, and screen captures on standard CPU hardware.

---

## Features

* **Real-Time Hand Landmark Tracking:** Uses Google MediaPipe `HandLandmarker` (Tasks API) at 640x480 resolution for low-latency CPU execution.
* **Smoothed Cursor Control:** Maps index finger coordinates within an active bounding zone to screen dimensions with exponential smoothing to reduce jitter.
* **Gesture Lock / Sleep Mode with Audio Feedback:** Toggles execution between `ACTIVE` and `LOCKED` states by holding the pinky finger extended for 1.2 seconds, paired with distinct system audio beeps to prevent accidental triggers.
* **Touchless Media & Feed Navigation:** Supports vertical scrolling (YouTube Shorts, Instagram Reels, webpages), play/pause toggling, system mute/unmute, and horizontal timeline seeking.
* **Instant Screen Capture:** Saves timestamped PNG screenshots locally to a `screenshots/` directory with audio confirmation via a dedicated two-finger gesture.
* **Minimal Technical HUD:** Displays live status (`ACTIVE` or `LOCKED`), triggered action feedback, lock hold progress, and real-time FPS in a compact top overlay.

---

## System Architecture

GestureFlow separates computer vision inference from operating system input dispatch across three modules:

    Webcam Feed (640x480)
            |
            v
    [ hand_tracker.py ]       -> MediaPipe HandLandmarker inference & 21-point landmark state extraction
            |
            v
    [ gesture_controller.py ] -> State machine, lock timer, audio feedback, cooldowns & PyAutoGUI actions
            |
            v
    [ main.py ]               -> Frame capture loop, HUD rendering & global exit handling

### Repository Structure

    GestureFlow/
    ├── hand_tracker.py          # MediaPipe Tasks wrapper and finger state extraction
    ├── gesture_controller.py    # Gesture mapping rules, audio feedback, cooldowns, and OS automation
    ├── main.py                  # Application entrypoint, OpenCV HUD renderer, and global exit listener
    ├── requirements.txt         # Python package dependencies
    ├── .gitignore               # Ignored cache, environment, and local capture files
    └── hand_landmarker.task     # Pre-trained MediaPipe float16 hand landmark model

---

## Gesture Mappings

All gestures operate on single-hand detection (`num_hands=1`). Cooldown timers prevent repeated unintended triggers.

| Hand Gesture | System Action | Trigger / Key Mapping | Cooldown |
| :--- | :--- | :--- | :--- |
| Pinky Finger Only (Hold 1.2s) | Lock / Unlock System | Toggles `ACTIVE` / `LOCKED` state with audio beep | 1.2s hold |
| Thumb + Pinky Extended | Quick Screenshot | Saves PNG to `screenshots/` with audio beep | 2.0s |
| Index Finger Only | Move Cursor | Smoothed `pyautogui.moveTo()` | Continuous |
| Index + Thumb Pinch | Left Click | `pyautogui.click()` (distance less than 30px) | 0.6s |
| Index + Middle Fingers Up | Scroll Down / Next Reel | `Down` arrow key | 0.65s |
| Index + Middle + Ring Fingers Up | Scroll Up / Previous Reel | `Up` arrow key | 0.65s |
| Thumb Extended Left / Right | Rewind / Forward | `Left` / `Right` arrow keys | 0.7s |
| Open Palm (All 5 Fingers Extended) | Play / Pause | `Space` key | 1.2s |
| Index + Pinky Extended | Mute / Unmute Audio | `Volume Mute` media key | 1.2s |

---

## Installation & Setup

### Prerequisites

* Python 3.10 or higher
* Integrated or USB webcam

### 1. Clone the Repository

    git clone https://github.com/Yashika-19092007/GestureFlow.git
    cd GestureFlow

### 2. Install Dependencies

    pip install -r requirements.txt

### 3. Download the MediaPipe Hand Landmarker Model

Download the official `hand_landmarker.task` model file into the root project directory:

**Windows (PowerShell):**

    curl.exe -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

**macOS / Linux:**

    curl -L -o hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

### 4. Run the Application

    python main.py

Press `Ctrl + Shift + Q` globally from any window, press `Q` or `ESC` while the camera window is focused, or click the window close button (`X`) to exit cleanly.

---

## Privacy & Local Execution

All video frames are processed in local volatile memory (RAM). No video streams or camera frames are recorded, stored on disk, or transmitted over any network connection. Image files are written to disk only when the user explicitly triggers the screenshot gesture.