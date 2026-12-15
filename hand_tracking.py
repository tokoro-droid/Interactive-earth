import cv2
import mediapipe as mp
import time
import math
from earth_rendering import render_earth

model_path = "models/hand_landmarker.task"

base_options = mp.tasks.BaseOptions(model_asset_path=model_path) #tells mediapipe which trained model to load
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=base_options, #which model to use
    running_mode = VisionRunningMode.VIDEO, #We're processing continuous webcam frames.
    num_hands=2 #two hands
)
with HandLandmarker.create_from_options(options) as landmarker:
    camera = cv2.VideoCapture(0)
    print("Camera opened:", camera.isOpened())
    start_time = time.monotonic()
    last_timestamp_ms = -1
    creating = False
    object_visible = False

    Cx = 0
    Cy = 0
    radius = 0

    creation_threshold = 40
    rotation = 0
    grabbing = False
    previous_Mx = 0
    angular_velocity = 0
    previous_time = time.perf_counter()
    resizing = False
    resizing = False
    initial_distance = 0
    initial_radius = 0

    while True:
        current_time = time.perf_counter()
        dt = current_time - previous_time
        previous_time = current_time

        middle_midpoints = []
        midpoints = []
        pinch_states = []
        middle_pinch_states = []
        midpoints = []
        pinch_states = []
        pinch_threshold = 0.4
        success, frame = camera.read()
        if not success:
            print('connection failed')
            break
        height, width, channels = frame.shape
        timestamp_ms = int((time.monotonic() - start_time) * 1000)

        timestamp_ms = max(timestamp_ms, last_timestamp_ms + 1)

        last_timestamp_ms = timestamp_ms
        frame_RGB = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_RGB)
        result = landmarker.detect_for_video(mp_image, timestamp_ms)
        for i in range(len(result.hand_landmarks)):

            ### POSITIONING OF FINGERS AND HAND

            ## thumb, index
            thumb_x = result.hand_landmarks[i][4].x
            thumb_y = result.hand_landmarks[i][4].y
            index_x = result.hand_landmarks[i][8].x
            index_y = result.hand_landmarks[i][8].y
            x4 = int(thumb_x * width)
            y4 = int(thumb_y * height)
            x8 = int(index_x * width)
            y8 = int(index_y * height)
            distance = math.sqrt((x4 - x8)**2 + (y4 -y8)**2)
            ## thumb, middle
            middle_x = result.hand_landmarks[i][12].x
            middle_y = result.hand_landmarks[i][12].y
            x12 = int(middle_x * width)
            y12 = int(middle_y * height)
            middle_distance = math.sqrt((x4 - x12)**2 + (y4 -y12)**2)
            ## wrist, base
            wrist_x = result.hand_landmarks[i][0].x
            wrist_y = result.hand_landmarks[i][0].y
            base_x = result.hand_landmarks[i][9].x
            base_y = result.hand_landmarks[i][9].y
            x0 = int(wrist_x * width)
            y0 = int(wrist_y * height)
            x9 = int(base_x * width)
            y9 = int(base_y * height)
            handsize = math.sqrt((x0 - x9)**2 + (y0 -y9)**2)
            ## midpoints
            midpoint_x = int((x4 + x8)/2)
            midpoint_y = int((y4 + y8)/2)
            midpoints.append((midpoint_x, midpoint_y))
            middle_midpoint_x = int((x4 + x12)/2)
            middle_midpoint_y = int((y4 + y12)/2)
            middle_midpoints.append((middle_midpoint_x, middle_midpoint_y))
            cv2.circle(frame, (midpoint_x, midpoint_y), 5, (255,255,255), -1)

            ### RATIO AND PINCH CLASSIFICATION
            if handsize > 0:
                ratio = distance / handsize
                pinching = ratio <= pinch_threshold
            else:
                pinching = False

            pinch_states.append(pinching)
            for j in range(21):
                if j == 8 or j == 4:
                    indextipx = result.hand_landmarks[i][j].x
                    indextipy = result.hand_landmarks[i][j].y
                    indextip_x = int(indextipx*width)
                    indextip_y = int(indextipy * height)
                    if pinching == True:
                        cv2.circle(frame, (indextip_x, indextip_y), 5, (255, 0, 0), -1)
                    else:
                        cv2.circle(frame, (indextip_x, indextip_y), 5, (0, 0, 255), -1)
                else:
                    indextipx = result.hand_landmarks[i][j].x
                    indextipy = result.hand_landmarks[i][j].y
                    indextip_x = int(indextipx*width)                                        
                    indextip_y = int(indextipy * height)
                    cv2.circle(frame, (indextip_x, indextip_y), 5, (0, 255, 0), -1)

        ### CREATION
        if len(result.hand_landmarks) == 2 and all(pinch_states):
            M1x, M1y = midpoints[0]
            M2x, M2y = midpoints[1]

            hand_distance = int(math.sqrt((M1x-M2x)**2 + (M1y-M2y)**2))
            distance_1 = math.sqrt((M1x-Cx)**2 + (M1y-Cy)**2)
            distance_2 = math.sqrt((M2x-Cx)**2 + (M2y-Cy)**2)
            both_touching = distance_1 <= radius and distance_2 <= radius
            if not creating and not resizing:
                if hand_distance < creation_threshold:
                    creating = True
                    object_visible = True
                    angular_velocity = 0
                    rotation = 0

                elif object_visible and both_touching:
                    resizing = True
                    initial_distance = hand_distance
                    initial_radius = radius
                    angular_velocity = 0
            if creating:
                Cx = int((M1x + M2x)/2)
                        
                Cy = int((M1y + M2y)/2)
                        
                radius = int(hand_distance/2)
            elif resizing:
                if initial_distance > 0:
                    scale = hand_distance/initial_distance
                    radius = initial_radius*scale
                    radius = max(20, min(250, radius))

        else:
            creating = False
            resizing = False

        ### ROTATION
        if object_visible and not creating and len(midpoints) == 1:
            if pinch_states[0]:
                Mx, My = midpoints[0]

                distance_to_earth = math.sqrt((Mx-Cx)**2 + (My-Cy)**2)
                touching_earth = distance_to_earth <= radius

                if touching_earth and not grabbing:
                    grabbing = True
                    previous_Mx = Mx
                    angular_velocity = 0

                elif grabbing:
                    dx = Mx - previous_Mx
                    previous_Mx = Mx

                    if radius > 0 and dt > 0:
                        rotation -= dx/radius
                        measured_velocity = -dx / (radius * dt)
                        angular_velocity = angular_velocity*0.8 + measured_velocity*0.2
            else:
                grabbing = False
        else:
            grabbing = False

        ### FREE ROTATION
        if object_visible and not grabbing and not creating and not resizing:
            rotation += 3*(dt * angular_velocity)
        if object_visible:
            #cv2.circle(frame, (Cx, Cy), radius, (255, 0, 0), 2)
            frame = render_earth(frame, Cx, Cy, radius, rotation)
        if dt > 0:
            fps = 1/dt
        else:
            fps = 0
        if creating:
            mode = "CREATING"
        elif resizing:
            mode = 'RESIZING'
        elif grabbing:
            mode = 'GRABBING'
        elif object_visible and abs(angular_velocity) > 0.05:
            mode = 'SPINNING'
        elif object_visible:
            mode = 'IDLE'
        else:
            mode = 'WAITING FOR CREATION'
        rotations = math.degrees(rotation) % 360
        detects = len(midpoints)

        ### DRAW BACKGROUND PANELS
        cv2.rectangle(frame, (10, 10), (340, 170), (20, 20, 20), -1)

        ### PERFORMANCE METRICS

        cv2.putText(frame, f"FPS: {fps:.1f}", (20, 30),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)

        cv2.putText(frame, f"Angular velocity: {angular_velocity:.2f} rad/s", (20, 55),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)

        cv2.putText(frame, f"Radius: {radius:.0f} px", (20, 80),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)

        cv2.putText(frame, f"Mode: {mode}", (20, 105),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (230,216,173), 1)

        cv2.putText(frame, f"Rotation: {rotations:.1f} deg", (20, 130),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)

        cv2.putText(frame, f"Hands detected: {detects}", (20, 155),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 1)

        cv2.imshow("Interactive Earth", frame)
        if cv2.waitKey(1) == ord('q'):
            break
    camera.release()
    cv2.destroyAllWindows()

print("Hand tracking model loaded!")
