import cv2
import numpy as np
from picamera2 import Picamera2

# ==============================
# CAMERA SETUP (LAZY INIT)
# ==============================
picam2 = None

def init_camera():
    global picam2
    if picam2 is None:
        picam2 = Picamera2()
        picam2.configure(picam2.create_preview_configuration(main={"size": (640, 480)}))
        picam2.start()
        print("[CAMERA] way.py camera initialized")

# ==============================
# CLEAN MASK
# ==============================
def clean_mask(mask):
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask

# ==============================
def get_line_info(show_debug=False):
    init_camera()
    frame = picam2.capture_array()
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

    frame = cv2.resize(frame, (640, 480))
    frame = frame[120:480, :]  # bottom 75%

    height, width = frame.shape[:2]
    center_x = width // 2

    # HSV black detection (slightly tightened)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower_black = np.array([0, 0, 0])
    upper_black = np.array([180, 255, 100])

    mask = cv2.inRange(hsv, lower_black, upper_black)
    mask = clean_mask(mask)  # 🔥 important

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    line_offset = None
    orientation = None
    angle = None
    line_found = False

    if contours:
        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)

        # 🔥 ignore tiny noise
        if area > 1000:
            x, y, w, h = cv2.boundingRect(largest)
            M = cv2.moments(largest)

            if M['m00'] != 0:
                cx = int(M['m10'] / M['m00'])

                # 🔥 normalized offset (-1 to 1)
                line_offset = (cx - center_x) / center_x
                line_found = True

                try:
                    [vx, vy, x0, y0] = cv2.fitLine(largest, cv2.DIST_L2, 0, 0.01, 0.01)
                    angle = float(np.arctan2(vy, vx) * 180 / np.pi)

                    # Orientation classification
                    if -15 <= angle <= 15:
                        if y + h > 250:
                            orientation = "horizontal_near"
                        else:
                            orientation = "horizontal_far"
                    elif abs(angle) >= 75:
                        orientation = "vertical"
                    else:
                        orientation = "diagonal"

                except:
                    orientation = "unknown"

                # ==============================
                # DEBUG
                # ==============================
                if show_debug:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)
                    cv2.line(frame, (cx, 0), (cx, height), (255,0,0), 2)
                    cv2.line(frame, (center_x, 0), (center_x, height), (0,0,255), 1)

                    cv2.putText(frame, f"Offset: {line_offset:.2f}", (10,25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,255), 2)

                    if angle is not None:
                        cv2.putText(frame, f"Angle: {angle:.1f}", (10,50),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

                    cv2.putText(frame, f"Orientation: {orientation}", (10,75),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,0), 2)

    if show_debug:
        cv2.imshow("Robot View", frame)
        cv2.imshow("Mask", mask)
        cv2.waitKey(1)

    return line_offset, angle, orientation, line_found, frame

# ==============================
def release_camera():
    picam2.stop()
    cv2.destroyAllWindows()