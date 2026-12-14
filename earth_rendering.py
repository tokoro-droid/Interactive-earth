import cv2
import numpy as np
import math
import time

texture = cv2.imread("earth.jpg")
height_tex, width_tex, channeltex = texture.shape

Lx = 0.6
Ly = 0
Lz = 0.8 #this should represent a lightsource

def render_earth(frame, Cx, Cy, radius, rotation):

    if radius <= 0:
        return frame

    height, width, channel = frame.shape

    Y, X = np.indices((height, width))

    X_centered = X - Cx 
    Y_centered = Y - Cy

    mask = X_centered**2 + Y_centered**2 <= radius**2

    Z = np.zeros((height, width), dtype=np.float32)
    Z[mask] = np.sqrt(radius**2 - X_centered[mask]**2 - Y_centered[mask]**2)

    Nx = X_centered[mask]/radius
    Ny = Y_centered[mask]/radius
    Nz = Z[mask]/radius

    latitude = np.arcsin(-Ny)
    longitude = np.arctan2(Nx,Nz) + rotation
    u = (longitude + np.pi)/ (2*np.pi)
    u = u % 1
    v = 1- (latitude+(np.pi/2))/np.pi

    texture_x = (u*(width_tex - 1)).astype(int)
    texture_y = (v*(height_tex -1)).astype(int)
    color = texture[texture_y, texture_x]

    dot_product = Nx * Lx + Ny * Ly + Nz * Lz
    intensity = np.maximum(0, dot_product)
    intensity = intensity.reshape(-1, 1)
    illuminated_color = color * intensity
    frame[mask] = illuminated_color

    return frame

if __name__ == "__main__":
    height = 480
    width = 640

    Cx = 150
    Cy = 200
    radius = 80

    rotation = 0
    angular_velocity = 1.0
    while True:
        start = time.perf_counter()

        image3d = np.zeros((height, width, 3), dtype=np.uint8)
        image3d = render_earth(image3d, Cx, Cy, radius, rotation)

        cv2.imshow('earth3D', image3d)

        if cv2.waitKey(1) == ord('q'):
            break
        end = time.perf_counter()
        duration = end - start
        rotation += duration * angular_velocity #rotates 1 rad/s
        fps = 1/duration
        print(round(fps, 2))

    cv2.destroyAllWindows()
