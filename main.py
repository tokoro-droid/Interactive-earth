import cv2
import numpy as np

camera = cv2.VideoCapture(0)

while True:
    success, frame = camera.read()
    if not success:
        print("Failed to capture frame")
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    contours, hierarchy = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    large_contours = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > 500:
            large_contours.append(contour)

    contour_frame = frame.copy()
    cv2.drawContours(contour_frame, large_contours, -1, (0, 255, 0) ,2)
    cv2.imshow('large contours', contour_frame)
    if cv2.waitKey(1) == ord('q'):
        break
print("Original shape:", frame.shape)
print("Grayscale shape:", gray.shape)

camera.release()
cv2.destroyAllWindows()