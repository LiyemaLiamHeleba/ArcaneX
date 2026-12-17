# AR Magic Show: Vanish (Windows 11)

## Setup (PowerShell in extracted folder)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --debug
```
No PowerShell activation policy change is needed.

## Calibration
1. Keep laptop/camera absolutely still. Clear the performance area of your body and ball. Press **B** to capture the clean background.
2. Hold a bright, uniformly coloured ball at the yellow centre crosshair. Press **C** to sample its colour.
3. Move the ball into the performance area, keeping it stationary in the image (ideally on a stand, not in a moving hand). Wave your hand horizontally across it to trigger Vanish.
4. Press **D** to toggle debug, **F** fullscreen, **R** to reset the trick, **Q** or **Esc** to quit.
5. Fullscreen from startup: `.\.venv\Scripts\python.exe main.py --fullscreen`

## Reality check
This is a 2D colour-mask/background-replacement prototype. The physical ball is still there. The illusion holds best when the ball stays still, lighting is stable, the camera is fixed, and your hand does not pass in front of the replacement area after triggering. The replacement uses the background captured at B, so moving people or changing scenery behind the ball will ghost. Recalibrate with B/C when lighting or position changes.

## Troubleshooting
- No camera: close Teams/Zoom/Windows Camera; check Settings > Privacy & security > Camera. Try `--camera 1`.
- Poor segmentation: choose a bright saturated ball not matching other objects; use diffuse light and sample C again.
- No wave: wave horizontally at ball height, within the camera frame; use `--debug` to confirm landmarks and green mask.
- Under 24 FPS: use `--width 480 --height 360` or close other webcam/CPU-heavy apps. CPU MediaPipe inference, HSV full-frame conversion, and blending are main bottlenecks.
- No sound: check output device and volume; video still runs if pygame audio initialization fails.
- If installation fails on enterprise-managed Windows, use an approved Python install and follow your organization's software policy.

## Implementation
Threaded capture reduces frame backlog. MediaPipe Hands (pinned legacy Solutions API) tracks 21 landmarks per hand. HSV segmentation locates the ball. A debounced horizontal hand movement triggers a 0.42 s smoothstep blend of the saved background into a frozen prop mask. If tracking is lost, the last mask is retained briefly, and an active vanish continues without new tracking.
