# Interactive Earth

A hand-gesture-controlled globe rendered over a live webcam feed.

## Overview

Interactive Earth is a Python computer-vision prototype that places a textured, shaded globe over a live webcam image. It uses MediaPipe hand landmarks to interpret pinch gestures and OpenCV/NumPy to render the globe into the camera frame.

The globe is rendered as a screen-space sphere using texture mapping and directional lighting. The project does not use a 3D engine or a GPU shader pipeline.

## Features

- Live webcam capture through OpenCV.
- Tracking of up to two hands with MediaPipe Tasks HandLandmarker.
- Thumb–index pinch detection normalized against hand size.
- Two-hand globe creation and resizing.
- One-hand horizontal rotation.
- Continued rotation after release using a simple angular-velocity model.
- On-screen metrics for FPS, angular velocity, globe radius, interaction mode, rotation and detected-hand count.
- A separate OpenCV contour-detection experiment in `main.py`.

## Gesture controls

| Action | Gesture | Result |
|---|---|---|
| Create a globe | Pinch with both hands and bring the pinch points within 40 pixels of each other. | Creates the globe between the hands. While the gesture is held, moving the hands apart changes its initial radius. |
| Resize the globe | Keep both hands pinched and place both pinch points inside the existing globe. | Moving the hands apart enlarges the globe; moving them together shrinks it. The resize radius is limited to 20–250 pixels. |
| Rotate the globe | Pinch with one hand and place the pinch point inside the globe. | Horizontal hand movement changes the globe's rotation. |
| Continue spinning | Release the pinch after rotating. | The globe continues rotating using its last angular velocity. The current implementation does not apply explicit rotational damping. |

The close-together two-hand gesture is checked before the zoom gesture, allowing a new globe to be created during an existing session.

## How it works

1. **Camera input:** OpenCV reads frames from camera index `0` and converts them from BGR to RGB.
2. **Hand tracking:** MediaPipe Tasks HandLandmarker processes the frames in VIDEO mode and returns up to 21 landmarks per detected hand.
3. **Gesture interpretation:** The application calculates a hand-relative thumb–index pinch ratio and uses pinch midpoints to determine creation, resizing and rotation.
4. **Globe rendering:** `earth_rendering.py` maps the Earth texture onto a projected sphere and applies simple directional diffuse shading.
5. **Display:** The rendered globe and runtime metrics are drawn over the webcam frame.

## Technology stack

- Python
- OpenCV (`cv2`) for camera capture, image processing and display
- MediaPipe Tasks for hand landmark detection
- NumPy for sphere geometry, texture sampling and lighting

PyTorch is not used by the current application source and was not present in the supplied environment metadata.

## Prerequisites and dependency notes

- A desktop computer with a working webcam and camera permission.
- A Python environment with compatible versions of OpenCV, MediaPipe and NumPy.
- The included Earth texture and MediaPipe hand-landmarker model.

The supplied Windows virtual environment records Python `3.12.10` and the following package versions:

| Package | Version recorded in the supplied environment |
|---|---:|
| MediaPipe | `1.3.0` |
| NumPy | `2.5.5` |
| opencv-python | `5.1.0.95` |
| opencv-contrib-python | `5.1.0.95` |

Both OpenCV distributions were present in the supplied environment. They provide the same `cv2` namespace; the inspected application uses standard OpenCV APIs and does not call contrib-specific APIs. A clean environment should use one OpenCV distribution rather than installing both.

These versions describe the archived local environment. They are not a verified cross-platform dependency specification. The supplied project does not include a `requirements.txt` file, and a clean installation has not been validated from this repository snapshot. The machine-specific `.venv` is intentionally excluded from the repository.

## Running the application

Run the main application from the repository root so that the relative paths to `earth.jpg` and `models/hand_landmarker.task` resolve correctly.

```bash
python hand_tracking.py
```

The application opens the webcam and displays the **Interactive Earth** window. Press `q` in the OpenCV window to quit.

The command above assumes that a compatible local Python environment has already been prepared and the required packages are installed.

## Repository structure

```text
interactive-earth/
├── README.md
├── .gitignore
├── earth.jpg
├── earth_rendering.py
├── hand_tracking.py
├── main.py
└── models/
    └── hand_landmarker.task
```

| File | Purpose |
|---|---|
| `hand_tracking.py` | Main application: camera capture, hand tracking, gesture state, globe interaction and HUD. |
| `earth_rendering.py` | Projects the Earth texture onto a sphere and applies directional shading. |
| `earth.jpg` | Earth surface texture used by the renderer (8192 × 4096 pixels). |
| `models/hand_landmarker.task` | MediaPipe hand-landmark model required by the main application. |
| `main.py` | Separate contour-detection experiment; it is not imported by the Interactive Earth application. |

## Known limitations

- Pinch and creation thresholds are fixed and may behave differently across cameras, resolutions, lighting conditions and users.
- Creation and zoom both use two-hand pinches. The close-hands creation condition takes priority over zoom.
- The creation radius is not clamped, while the zoom radius is limited to 20–250 pixels.
- Rotation uses horizontal hand movement only.
- The inertia model has no explicit friction or decay, so the globe can continue spinning without gradually slowing.
- The renderer rebuilds full-frame coordinate arrays and uses direct integer texture sampling rather than interpolation.
- Texture loading is not explicitly checked for failure.
- Camera cleanup is not protected by a `try/finally` block if an unexpected exception occurs.
- No automated test suite or portable dependency manifest is included.

## Project status

The supplied source represents a completed interactive prototype with globe creation, resizing, rotation and post-release spinning. It is not presented as a production-ready application. Manual webcam testing was documented during development; no automated regression tests are supplied.

No project version number was provided in the supplied files.

## License and asset provenance

No project license file was supplied, so no license has been added. The archive does not document the redistribution terms or provenance of `earth.jpg` or `models/hand_landmarker.task`. Verify the applicable rights and attribution requirements before public redistribution.
