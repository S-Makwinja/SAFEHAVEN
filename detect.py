import cv2
import numpy as np
from picamera2 import Picamera2

# ==============================
# CAMERA SETUP
# ==============================
picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(main={"size": (640, 480)}))
picam2.start()

# ==============================
# HELPER: CLEAN MASK
# ==============================
def clean_mask(mask):
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)   # remove noise
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)  # fill gaps
    return mask

# ==============================
# SCAN FUNCTION
# ==============================
def scan_for_blocks(show=True):
    frame = picam2.capture_array()
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    frame = cv2.resize(frame, (640, 480))

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # HSV ranges (tweak if needed)
    lower_red1 = np.array([0, 50, 50])
    upper_red1 = np.array([15, 255, 255])
    lower_red2 = np.array([165, 50, 50])
    upper_red2 = np.array([180, 255, 255])

    lower_green = np.array([36, 80, 50])
    upper_green = np.array([86, 255, 255])

    mask_red = cv2.inRange(hsv, lower_red1, upper_red1) | \
               cv2.inRange(hsv, lower_red2, upper_red2)

    mask_green = cv2.inRange(hsv, lower_green, upper_green)

    # 🔥 CLEAN MASKS (important)
    mask_red = clean_mask(mask_red)
    mask_green = clean_mask(mask_green)

    contours_red, _ = cv2.findContours(mask_red, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours_green, _ = cv2.findContours(mask_green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    blocks = []
    frame_center = frame.shape[1] / 2

    # ==============================
    # RED
    # ==============================
    for contour in contours_red:
        area = cv2.contourArea(contour)

        if area > 800:  # slightly higher threshold
            x, y, w, h = cv2.boundingRect(contour)

            # 🔥 normalize offset (-1 to 1)
            center_x = x + w / 2
            offset = (center_x - frame_center) / frame_center

            blocks.append(('red', offset, area))

            if show:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                cv2.putText(frame, f"Red {offset:.2f}", (x, y-5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,255), 2)

    # ==============================
    # GREEN
    # ==============================
    for contour in contours_green:
        area = cv2.contourArea(contour)

        if area > 800:
            x, y, w, h = cv2.boundingRect(contour)

            center_x = x + w / 2
            offset = (center_x - frame_center) / frame_center

            blocks.append(('green', offset, area))

            if show:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Green {offset:.2f}", (x, y-5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

    if show:
        cv2.imshow("Detection", frame)
        cv2.waitKey(1)

    return blocks

# ==============================
# TARGET SELECTION
# ==============================
def select_target(blocks):
    if not blocks:
        return None

    # prioritize largest object
    blocks.sort(key=lambda b: b[2], reverse=True)
    return blocks[0]

# ==============================
# TRACK SPECIFIC COLOR
# ==============================
def track_target(target_color, show=True):
    blocks = scan_for_blocks(show=show)

    same_color = [b for b in blocks if b[0] == target_color]

    if same_color:
        target = max(same_color, key=lambda b: b[2])
        return target[0], target[1]

    return 'none', 0