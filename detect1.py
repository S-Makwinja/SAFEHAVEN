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
# HELPER: NORMALIZE LIGHTING
# ==============================
def normalize_lighting(frame):
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lab[:, :, 0] = clahe.apply(lab[:, :, 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

# ==============================
# SCAN FUNCTION
# ==============================
def scan_for_blocks(show=True):
    frame = picam2.capture_array()
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    frame = cv2.resize(frame, (640, 480))

    # Normalize lighting before detection
    frame = normalize_lighting(frame)

    # Split into BGR channels and compute color ratios
    b, g, r = cv2.split(frame.astype(np.float32))
    total = b + g + r + 1  # +1 avoids division by zero

    red_ratio = r / total
    green_ratio = g / total

    # Red: red channel dominates and pixel is bright enough
    mask_red = ((red_ratio > 0.45) & (r > 60)).astype(np.uint8) * 255

    # Green: green channel dominates, brighter than red, and pixel is bright enough
    mask_green = ((green_ratio > 0.40) & (g > 60) & (green_ratio > red_ratio)).astype(np.uint8) * 255

    # Clean masks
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
        if area > 8000:
            x, y, w, h = cv2.boundingRect(contour)
            center_x = x + w / 2
            offset = (center_x - frame_center) / frame_center
            blocks.append(('red', offset, area))
            if show:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                cv2.putText(frame, f"Red {offset:.2f}", (x, y-5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    # ==============================
    # GREEN
    # ==============================
    for contour in contours_green:
        area = cv2.contourArea(contour)
        if area > 5000:
            x, y, w, h = cv2.boundingRect(contour)
            center_x = x + w / 2
            offset = (center_x - frame_center) / frame_center
            blocks.append(('green', offset, area))
            if show:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, f"Green {offset:.2f}", (x, y-5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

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