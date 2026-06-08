import time
import cv2
import numpy as np

try:
    from picamera2 import Picamera2
    PICAMERA_AVAILABLE = True
except ImportError:
    PICAMERA_AVAILABLE = False

# Expected physical block size in cm
EXPECTED_WIDTH_CM = 3.5
EXPECTED_HEIGHT_CM = 5.0

# Calibration: pixels per centimeter at the working distance.
# Adjust this value to match your camera and setup.
PIXELS_PER_CM = 40.0

# HSV color ranges for the tracked cube colors.
COLOR_RANGES = {
    'red': [
        (np.array([0, 60, 50]), np.array([10, 255, 255])),
        (np.array([170, 60, 50]), np.array([180, 255, 255]))
    ],
    'green': [
        (np.array([35, 60, 50]), np.array([85, 255, 255]))
    ]
}


def clean_mask(mask):
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    return mask


def get_color_mask(hsv, color_name):
    ranges = COLOR_RANGES[color_name]
    mask = None
    for lower, upper in ranges:
        new_mask = cv2.inRange(hsv, lower, upper)
        mask = new_mask if mask is None else cv2.bitwise_or(mask, new_mask)
    return clean_mask(mask)


def approximate_size_cm(pixel_size):
    return pixel_size / PIXELS_PER_CM


def classify_block_size(w, h):
    width_cm = approximate_size_cm(w)
    height_cm = approximate_size_cm(h)
    expected_ratio = EXPECTED_WIDTH_CM / EXPECTED_HEIGHT_CM
    actual_ratio = width_cm / height_cm if height_cm > 0 else 0
    ratio_match = abs(actual_ratio - expected_ratio) < 0.25

    if ratio_match and abs(width_cm - EXPECTED_WIDTH_CM) < 1.5 and abs(height_cm - EXPECTED_HEIGHT_CM) < 1.5:
        return 'expected_cube'

    area = w * h
    if area >= 18000:
        return 'large'
    if area >= 7000:
        return 'medium'
    return 'small'


def location_label(center_x, center_y, frame_w, frame_h):
    horizontal = 'center'
    vertical = 'middle'

    if center_x < frame_w * 0.33:
        horizontal = 'left'
    elif center_x > frame_w * 0.66:
        horizontal = 'right'

    if center_y < frame_h * 0.33:
        vertical = 'top'
    elif center_y > frame_h * 0.66:
        vertical = 'bottom'

    return f'{vertical}-{horizontal}'


def find_blocks(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    blocks = []

    for color_name in COLOR_RANGES:
        mask = get_color_mask(hsv, color_name)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 2000:
                continue

            x, y, w, h = cv2.boundingRect(contour)
            if w < 20 or h < 20:
                continue

            center_x = x + w / 2
            center_y = y + h / 2
            location = location_label(center_x, center_y, frame.shape[1], frame.shape[0])
            size_class = classify_block_size(w, h)
            width_cm = approximate_size_cm(w)
            height_cm = approximate_size_cm(h)

            blocks.append({
                'color': color_name,
                'bbox': (x, y, w, h),
                'area': area,
                'width_cm': width_cm,
                'height_cm': height_cm,
                'location': location,
                'size_class': size_class,
                'center': (center_x, center_y)
            })

    return blocks


def draw_blocks(frame, blocks):
    for block in blocks:
        x, y, w, h = block['bbox']
        color_name = block['color']
        label = f"{color_name} | {block['location']}"

        if color_name == 'red':
            box_color = (0, 0, 255)
        else:
            box_color = (0, 255, 0)

        cv2.rectangle(frame, (x, y), (x + w, y + h), box_color, 2)
        cv2.putText(frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, box_color, 2)
        cv2.putText(frame, f"{block['width_cm']:.1f}x{block['height_cm']:.1f}cm", (x, y + h + 15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, box_color, 2)


def create_camera():
    if PICAMERA_AVAILABLE:
        camera = Picamera2()
        camera.configure(camera.create_preview_configuration(main={'size': (640, 480)}))
        camera.start()
        return camera

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError('Unable to open Pi camera or webcam.')
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return cap


def capture_frame(camera):
    if PICAMERA_AVAILABLE:
        frame = camera.capture_array()
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        return frame

    ok, frame = camera.read()
    if not ok:
        raise RuntimeError('Frame capture failed.')
    return frame


def run_detection_loop():
    camera = create_camera()
    print('Starting detect_only. Press q to quit.')

    try:
        while True:
            frame = capture_frame(camera)
            blocks = find_blocks(frame)
            draw_blocks(frame, blocks)

            for block in blocks:
                print(f"Detected {block['color']} block at {block['location']}")

            cv2.imshow('detect_only', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

            time.sleep(0.05)

    finally:
        if PICAMERA_AVAILABLE:
            camera.close()
        else:
            camera.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    run_detection_loop()
