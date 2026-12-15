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

## Mathematical Foundations

Interactive Earth combines 2D geometry, proportional scaling, angular motion, spherical coordinate transformations and vector-based lighting to create a gesture-controlled globe.

### 1. Hand Geometry and Pinch Detection

Euclidean distance measures the separation between two landmarks:

$$
d=\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}
$$

To make pinch detection independent of apparent hand size, the distance between the thumb tip and index fingertip is normalized against hand size (wrist to middle-finger base).

$$
\text{Pinch Ratio}=
\frac{d_{\text{thumb,index}}}{d_{\text{wrist,base}}}
$$

A pinch is detected when the ratio is **≤ 0.4**.

### 2. Globe Creation and Resizing

The midpoint between two pinch positions determines the globe centre:

$$
C=\left(\frac{x_1+x_2}{2},\frac{y_1+y_2}{2}\right)
$$

During creation, the radius is calculated from the distance between both hands:

$$
r=\frac{d_{\text{hands}}}{2}
$$

For resizing, proportional scaling is applied using the initial and current hand separation:

$$
r_{\text{new}}=
r_{\text{initial}}
\frac{d_{\text{current}}}{d_{\text{initial}}}
$$

The resizing radius is constrained to 20–250 pixels. Creation and resizing are distinguished by gesture conditions, with creation taking priority.

### 3. Rotation and Angular Inertia

Horizontal hand movement is converted into angular displacement using the relationship between arc length and radius:

$$
\Delta\theta=-\frac{\Delta x}{r}
$$

Angular velocity is estimated using elapsed time:

$$
\omega_{\text{measured}}=
-\frac{\Delta x}{r\Delta t}
$$

To reduce sudden changes, exponential smoothing combines the previous velocity with the latest measurement:

$$
\omega_{\text{new}}=
0.8\omega_{\text{previous}}+
0.2\omega_{\text{measured}}
$$

When the hand is released, the globe continues rotating using its stored angular velocity:

$$
\theta_{\text{new}}=
\theta+\omega\Delta t
$$

The current implementation does not apply explicit friction or rotational damping, allowing the globe to continue spinning after release.

### 4. Three-Dimensional Sphere Geometry

The globe is represented mathematically as a sphere:

$$
x^2+y^2+z^2=r^2
$$

Solving for the depth of each visible surface pixel:

$$
z=\sqrt{r^2-x^2-y^2}
$$

This allows a spherical surface to be projected into the two-dimensional webcam image without using a 3D engine.

Surface normals are calculated by dividing the coordinates by the sphere radius:

$$
\vec N=
\left(\frac{x}{r},\frac{y}{r},\frac{z}{r}\right)
$$

### 5. Spherical Texture Mapping

The surface normals are converted into latitude and longitude coordinates:

$$
\phi=\arcsin(-N_y)
$$

$$
\lambda=\operatorname{atan2}(N_x,N_z)+\theta
$$

These angles are transformed into normalized texture coordinates, allowing the flat Earth image to be sampled at the corresponding position on the sphere.

$$
u=\left(\frac{\lambda+\pi}{2\pi}\right)\bmod 1
$$

$$
v=1-\frac{\phi+\pi/2}{\pi}
$$

The resulting coordinates are mapped to the original texture's pixel dimensions.

### 6. Directional Lighting

To create depth and shading, each surface pixel is illuminated according to the angle between its surface normal and a fixed light direction:

$$
\vec L=(0.6,0,0.8)
$$

Lighting intensity is calculated using the dot product:

$$
I=\max(0,\vec N\cdot\vec L)
$$

The resulting intensity is multiplied by the sampled Earth texture colour, producing directional diffuse shading across the globe.

---

**Mathematical concepts demonstrated:** Euclidean geometry, coordinate transformations, proportional scaling, trigonometry, angular kinematics, exponential smoothing, spherical geometry, texture mapping and vector mathematics.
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
