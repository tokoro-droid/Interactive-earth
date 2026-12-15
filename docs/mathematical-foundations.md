# Mathematical Foundations

This document explains the mathematical ideas used by the current Interactive Earth implementation. It is based on the original handwritten development notes and checked against `hand_tracking.py` and `earth_rendering.py`.

The notebook photographs are retained separately in [`development-notes/original-mathematical-notes.pdf`](development-notes/original-mathematical-notes.pdf).

> **Scope:** The handwritten pages include working derivations and exploration. The equations below describe the implementation in the supplied source files; where exploratory notation differs, the code is the reference for what currently runs.

## Processing overview

```mermaid
flowchart LR
    A[Webcam frame] --> B[MediaPipe landmarks]
    B --> C[Pinch and hand geometry]
    C --> D[Create / resize / rotate]
    D --> E[Sphere mask and depth]
    E --> F[Texture coordinates]
    F --> G[Directional lighting]
    G --> H[Rendered webcam frame]
```

## 1. Hand geometry and pinch detection

MediaPipe landmarks are normalized to the frame. The application converts the relevant landmark coordinates into pixels:

\[
x_{\text{px}}=x_{\text{norm}}W,\qquad
y_{\text{px}}=y_{\text{norm}}H
\]

The thumb tip (landmark 4) and index fingertip (landmark 8) are used for pinch detection. Their Euclidean distance is:

\[
d_{\text{pinch}}=
\sqrt{(x_4-x_8)^2+(y_4-y_8)^2}
\]

To account for apparent hand size, this distance is divided by the distance from the wrist (landmark 0) to the middle-finger base (landmark 9):

\[
d_{\text{hand}}=
\sqrt{(x_0-x_9)^2+(y_0-y_9)^2}
\]

\[
\text{pinch ratio}=
\frac{d_{\text{pinch}}}{d_{\text{hand}}}
\]

A pinch is detected when the ratio is **at most 0.4**. If the hand-size distance is zero, the application does not classify the hand as pinching.

The pinch position is the midpoint between the thumb and index fingertip:

\[
M=\left(\frac{x_4+x_8}{2},\frac{y_4+y_8}{2}\right)
\]

## 2. Globe creation and resizing

With two detected hands, the application measures the distance between their pinch midpoints:

\[
d_{\text{hands}}=
\sqrt{(M_{1x}-M_{2x})^2+(M_{1y}-M_{2y})^2}
\]

When both hands are pinching and their midpoints are closer than **40 pixels**, a globe is created. Its centre and initial radius are:

\[
C_x=\frac{M_{1x}+M_{2x}}{2},\qquad
C_y=\frac{M_{1y}+M_{2y}}{2}
\]

\[
r=\frac{d_{\text{hands}}}{2}
\]

For resizing, both pinch midpoints must lie inside the existing globe. The current hand separation is compared with the separation recorded when resizing began:

\[
s=\frac{d_{\text{current}}}{d_{\text{initial}}}
\]

\[
r_{\text{new}}=r_{\text{initial}}s
\]

The resized radius is constrained to **20–250 pixels**. The close-hands creation condition is checked before the resize condition, so creation has priority.

## 3. Rotation and angular inertia

A one-hand pinch rotates the globe when its pinch midpoint is inside the globe. Only horizontal hand movement is used.

For horizontal displacement \(\Delta x\) and globe radius \(r\), the angular displacement is:

\[
\Delta\theta=-\frac{\Delta x}{r}
\]

The negative sign defines the direction of rotation used by the application. With elapsed frame time \(\Delta t\), measured angular velocity is:

\[
\omega_{\text{measured}}=
-\frac{\Delta x}{r\Delta t}
\]

The measured velocity is smoothed with the previous value:

\[
\omega_{\text{new}}=
0.8\omega_{\text{previous}}+
0.2\omega_{\text{measured}}
\]

After the hand is released, the globe continues rotating using the stored angular velocity:

\[
\theta_{\text{new}}=\theta+\omega\Delta t
\]

The implementation does not apply explicit friction or rotational damping, so the globe does not gradually slow down by itself.

## 4. Screen-space sphere geometry

The renderer positions a sphere in the webcam frame using a centre \((C_x,C_y)\) and radius \(r\). Each frame pixel is translated into coordinates relative to that centre:

\[
X_c=X-C_x,\qquad Y_c=Y-C_y
\]

A pixel belongs to the sphere when:

\[
X_c^2+Y_c^2\leq r^2
\]

For pixels inside this circular mask, the visible sphere depth is:

\[
Z=\sqrt{r^2-X_c^2-Y_c^2}
\]

The surface normal is the normalized position:

\[
\vec N=(N_x,N_y,N_z)=
\left(\frac{X_c}{r},\frac{Y_c}{r},\frac{Z}{r}\right)
\]

This produces a three-dimensional sphere projection directly in a two-dimensional image. The project does not use a 3D engine or GPU shader pipeline.

## 5. Spherical texture mapping

The surface normal is converted into latitude and longitude:

\[
\phi=\arcsin(-N_y)
\]

\[
\lambda=\operatorname{atan2}(N_x,N_z)+\theta
\]

The longitude includes the current globe rotation \(\theta\). The angles are mapped to normalized texture coordinates:

\[
u=\left(\frac{\lambda+\pi}{2\pi}\right)\bmod 1
\]

\[
v=1-\frac{\phi+\pi/2}{\pi}
\]

The normalized coordinates are converted into integer texture pixel positions:

\[
x_{\text{texture}}=
\operatorname{int}\left(u(W_{\text{tex}}-1)\right)
\]

\[
y_{\text{texture}}=
\operatorname{int}\left(v(H_{\text{tex}}-1)\right)
\]

The renderer samples the Earth image at those positions. The current implementation uses direct integer pixel lookup rather than interpolated texture sampling.

## 6. Directional lighting

The renderer uses a fixed light direction:

\[
\vec L=(0.6,0,0.8)
\]

For each visible sphere pixel, diffuse intensity is calculated with the dot product of the surface normal and light direction:

\[
I=\max(0,\vec N\cdot\vec L)
\]

The sampled texture colour is multiplied by this intensity. Surfaces facing away from the light receive zero diffuse intensity, creating the shaded globe appearance.

## 7. Frame-rate-independent motion and performance

The elapsed time between frames is measured as \(\Delta t\). The displayed frame rate is estimated by:

\[
\text{FPS}=\frac{1}{\Delta t}
\]

Free rotation advances by angular velocity multiplied by elapsed time:

\[
\Delta\theta=\omega\Delta t
\]

Using elapsed time rather than a fixed rotation increment makes the rotation step depend on time, not on the number of frames rendered.

The renderer also uses NumPy array operations:

- `np.indices` creates coordinate grids for the frame.
- A Boolean sphere mask selects pixels inside the projected globe.
- Depth, normals, texture coordinates and lighting are calculated as arrays.
- Texture colours are sampled for the selected pixels together.

This avoids a Python loop over every image pixel. The hand and landmark processing still uses ordinary loops over the detected hands and landmarks.

## Implementation summary

| Mathematical idea | Where it is used |
|---|---|
| Euclidean distance and ratios | Pinch detection and hand separation |
| Midpoint geometry | Globe centre and pinch position |
| Proportional scaling | Globe resizing |
| Arc length and angular motion | Hand-controlled rotation |
| Time-based kinematics | Angular velocity and free spinning |
| Circle and sphere geometry | Visible sphere mask and depth |
| Spherical coordinates | Earth texture lookup |
| Vector dot product | Directional diffuse lighting |
| Array operations and Boolean masks | Per-frame rendering efficiency |

