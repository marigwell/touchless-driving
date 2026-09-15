# Touchless Driving

Control Trackmania 2020 with hand gestures and a webcam. This Python project uses OpenCV to capture video, MediaPipe to track two hands, and Windows keyboard input to accelerate, brake, steer, respawn, and restart a race. 

The controller treats your hands like a virtual steering wheel: their relative positions determine steering direction and strength, while hand geometry selects acceleration or braking.

## Team

- Jim Marigmen
- Mackenzie Sinson
- Justin Chalichemala

## Features

- Track up to two hands, with 21 landmarks per hand.
- Send keyboard commands directly through the Windows `SendInput` API.
- Select action keys 1–5 according to steering strength.
- Display a mirrored camera preview, hand landmarks, loop FPS, control indicators, and steering strength.
- Reduce tracking work with a lightweight model, a 320 × 240 processing image, and inference on alternate frames.

## Requirements

- A Windows PC and webcam.
- Python 3.11, 64-bit, as the suggested starting environment.
- Trackmania 2020, running with a window titled `Trackmania`.
- In-game bindings matching the keys below.

This is a prototype. The suggested dependencies have not been validated in a full webcam/game session for this package.

## Installation

Download and extract the repository, or clone it. Open PowerShell in the project folder and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The commands use the virtual environment directly, so activation is unnecessary.

The code uses the legacy `mp.solutions.hands` API. The requirements select MediaPipe 0.10.21, whose [package setup exposes that API](https://github.com/google-ai-edge/mediapipe/blob/v0.10.21/setup.py). Its [published distributions](https://pypi.org/project/mediapipe/0.10.21/) include Windows builds. OpenCV's contrib package provides `cv2`; do not install multiple OpenCV variants into this environment. `ctypes` and `time` are included with Python.

## Run the controller

1. Connect your webcam and launch Trackmania 2020.
2. Check the game's bindings against the table below and enter a playable session.
3. Run:

   ```powershell
   .\.venv\Scripts\python.exe touchless_driving.py
   ```

4. Keep both hands visible, separated, and well lit. Hold them like a virtual steering wheel and adjust their height difference to steer.
5. Allow the initial delay of roughly 36 camera-loop frames. The same delay follows a restart or respawn gesture.
6. Keep the game focused while driving. Keyboard input goes to the foreground application.
7. To exit, remove both hands from view so the controller can release its keys, then focus the **User Camera** window and press **Esc**.

## Controls

| Action | Gesture or detection rule | Key sent |
| --- | --- | --- |
| Accelerate | Both hands meet the acceleration geometry rule described below | Up arrow |
| Brake | Both hands meet the braking geometry rule described below | Down arrow |
| Steer | Change the relative height of your wrists; direction also depends on the first hand's wrist/thumb-base orientation | Left / right arrow |
| Steering strength | A normalized wrist-height difference selects one of five levels | 1–5 |
| Restart / give up | Bring index fingertips close together horizontally and vertically while keeping thumb tips horizontally separated | Delete |
| Respawn | Bring thumb tips close together horizontally and vertically | Backspace |

The preview labels **W / S / A / D** represent acceleration, braking, left, and right; the script actually sends **arrow keys**. Blue indicates an active control and yellow an inactive control.

### How gestures are calculated

Acceleration and braking use a landmark ratio for each hand:

```text
ratio = horizontal distance from wrist to thumb base
        / vertical distance from wrist to middle fingertip
```

Both ratios below `0.4` select acceleration; both at or above `0.4` select braking. A mixed pair selects a steering-only branch. These are geometric rules, so this version does not reliably map them to named gestures such as an open palm or a fist. Adjust your pose while watching the preview indicators.

Steering strength is the absolute vertical distance between wrists, divided by the first tracked hand's wrist-to-middle-knuckle vertical distance, multiplied by `35`, and capped at `100`. It is a normalized score, not a measured angle in degrees. The normal acceleration/braking steering branches use a dead zone of `10`.

| Steering score | Action key |
| --- | --- |
| 0–28 | 1 |
| 29–46 | 2 |
| 47–64 | 3 |
| 65–82 | 4 |
| 83–100 | 5 |

Configure the game to use these action keys as intended. The script sends discrete keyboard commands, not an analog steering axis.

Restart requires index-tip differences below 25 pixels horizontally and 5 vertically, with thumb-tip horizontal separation above 35 pixels. Respawn requires thumb-tip differences below 25 pixels horizontally and 5 vertically. Restart takes priority if both rules match. Coordinates use the captured image size.

## Configuration

Edit the values in `touchless_driving.py`:

| Setting | Default | Purpose |
| --- | --- | --- |
| `cv2.VideoCapture(0)` | `0` | Webcam index; try `1` for another camera |
| `game_type` | `3` | Trackmania 2020 |
| Capture resolution | 640 × 480 | Requested camera resolution; hardware may choose another |
| Processing resolution | 320 × 240 | Image size used for hand detection |
| `model_complexity` | `0` | Lightweight hand model |
| Detection / tracking confidence | `0.5` / `0.5` | MediaPipe confidence thresholds |
| `multiplier` in `detect_pose()` | `35` | Steering sensitivity |
| `no_steer_threshold` | `10` | Steering dead zone in normal driving branches |
| `restart_threshold` | `35` | Delay threshold in camera-loop frames |

Game types `0`, `1`, and `2` are placeholders that print an unimplemented-controls message. Their presence does not mean those games are supported.

## Known limitations and troubleshooting

- **Game window not found:** Open Trackmania first. The title must exactly match `Trackmania`, or the script raises `WindowNotFoundError`.
- **Camera does not open:** Check Windows camera access, close other camera applications, and try another camera index.
- **Missing `mediapipe.solutions`:** Use the supplied requirements in a fresh Python 3.11 virtual environment. This code depends on an older API.
- **Only one hand visible:** The current code neither updates controls nor releases held keys in this state. Remove both hands to trigger the no-hands release branch before resuming.
- **Exit or camera failure:** There is no unconditional key-release cleanup on exit or exception. A future revision should release all controls in a `finally` block.
- **Unexpected steering or gestures:** Hand order is not stabilized across frames, thresholds are heuristic, and restart/respawn gestures have no dedicated hold-to-confirm filter.
- **Performance:** Displayed FPS measures the camera loop, not hand-inference FPS. Alternate frames reuse the previous tracking result. No benchmark is provided.

## Project files

```text
touchless-driving/
├── touchless_driving.py   # Original controller script
├── requirements.txt      # Suggested dependency versions
├── .gitignore            # Local files excluded from Git
└── README.md
```

## Possible improvements

- Release all keys whenever fewer than two hands are detected and during shutdown.
- Add gesture calibration, smoothing, and stable hand identity tracking.
- Add a pause toggle and hold-to-confirm restart gestures.
- Move camera, game, and threshold settings into a configuration file.
- Add a gameplay demonstration and record tested hardware and dependency versions.

## Credits and licensing

Built with OpenCV, MediaPipe, pywin32, and Python's `ctypes` module.

The supplied source attributes its keyboard-input helpers to [this Stack Overflow discussion](https://stackoverflow.com/questions/14489013/simulate-python-keypresses-for-controlling-a-game). Those attribution comments are preserved. No project license has been selected in this package; third-party code retains its applicable terms.
