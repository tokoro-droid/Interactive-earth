# Interactive Earth

A hand-gesture-controlled globe rendered over a live webcam feed.

## Overview

Interactive Earth is a Python computer-vision prototype that places a textured, shaded globe over a live webcam image. It uses MediaPipe hand landmarks to interpret pinch gestures and OpenCV/NumPy to render the globe into the camera frame.

The globe is rendered as a screen-space sphere using texture mapping and directional lighting. The project does not use a 3D engine or a GPU shader pipeline.

## Demonstration

Real-time hand tracking, globe creation, resizing and rotation.

<details>
<summary>Watch the 29-second demonstration</summary>

https://github.com/user-attachments/assets/d5ea45f7-c80a-48ff-af50-71a9480d21a4

</details>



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

## Prerequisites and dependency notes

- A desktop computer with a working webcam and camera permission.
- A Python environment with compatible versions of OpenCV, MediaPipe and NumPy.
- The included Earth texture and MediaPipe hand-landmarker model.

Th used Windows virtual environment used Python `3.12.10` and the following package versions:

| Package | Version recorded in the supplied environment |
|---|---:|
| MediaPipe | `1.3.0` |
| NumPy | `2.5.5` |
| opencv-python | `5.1.0.95` |
| opencv-contrib-python | `5.1.0.95` |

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
- Creation and zoom both use two-hand pinches. The close-hands creation condition takes priority over zoom.(as of now this is intended)
- The creation radius is not clamped, while the zoom radius is limited to 20–250 pixels. (for creation, the pinch is at the edge so the max size is the window its in as the hands disappear) 
- Rotation uses horizontal hand movement only.
- The inertia model has no explicit friction or decay, so the globe can continue spinning without gradually slowing.

## Project status

Interactive Earth is a completed, independently developed computer vision project built with Python, OpenCV and MediaPipe.

The application implements real-time hand tracking and gesture-based interaction, allowing users to create, resize and rotate a textured Earth globe using a webcam.

The project was manually tested during development. The repository contains the completed implementation. No automated test suite is included.

## Asset Credits

### Earth Texture

Earth texture sourced from NASA Goddard Space Flight Center Scientific Visualization Studio.

- Source: Equirectangular Projected Earth for "LARGEST"
- NASA SVS ID: 3615
- [Original NASA source](https://svs.gsfc.nasa.gov/3615/)

Blue Marble Next Generation data courtesy of Reto Stockli (NASA/GSFC) and NASA's Earth Observatory.

### Hand Landmark Model

The hand detection model (`models/hand_landmarker.task`) is provided by Google MediaPipe.

- Model: MediaPipe Hand Landmarker
- License: Apache License 2.0
- [Official documentation](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker)
- [Model license information](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20%28Lite_Full%29%20with%20Fairness%20Oct%202021.pdf)

This is an independently developed project and is not affiliated with or endorsed by NASA or Google.
