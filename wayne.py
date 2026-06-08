from vision.way import get_line_info, release_camera
import time
from sensors import motor_driver as drive
from sensors.imu import IMUYawTracker

imu = IMUYawTracker()

# === Robot States ===
entered = False
entry_started = False
entry_timer = 0
last_offset = 0

def get_angle_diff(a1, a2):
    diff = (a2 - a1 + 180) % 360 - 180
    return diff

def turn_soft_right(speed, duration):
    drive.turn_right(speed, 0.05)
    time.sleep(duration)
    drive.stop_motors()

def turn_soft_left(speed, duration):
    drive.turn_left(speed, 0.05)
    time.sleep(duration)
    drive.stop_motors()

try:
    drive.setup()

    while True:
        line_offset, angle, orientation, line_found, _ = get_line_info(show_debug=True)

        if not line_found:
            print("No line detected")
            drive.stop_motors()
            continue

        print(f"Offset: {line_offset}, Orientation: {orientation}")

        if not entered:
            if not entry_started:
                if orientation == "horizontal_far":
                    print("Approaching horizontal line...")
                    drive.forward(35, 0.2)
                    drive.stop_motors()

                elif orientation == "horizontal_near":
                    print("Initiating diagonal entry with soft right...")
                    turn_soft_right(50, 0.25)  # soft nudge right
                    drive.forward(45, 0.25)
                    entry_started = True
                    entry_timer = time.time()
                    last_offset = line_offset

            else:  # entry_started = True
                if orientation == "diagonal":
                    print("Tracking offset during diagonal entry...")
                    if abs(line_offset) < abs(last_offset):
                        print("Offset improving — continue forward")
                        drive.forward(45, 0.2)
                    else:
                        print("Offset getting worse — adjust softly right")
                        turn_soft_right(45, 0.15)
                    last_offset = line_offset

                elif orientation == "vertical":
                    print("Vertical line detected — entry complete!")
                    entered = True
                    drive.stop_motors()

                elif time.time() - entry_timer > 2.0:
                    print("Timeout — forcing vertical entry.")
                    entered = True
                    drive.stop_motors()

        else:
            # === Normal post-entry vertical line following ===
            if orientation == "vertical":
                if abs(line_offset) < 15:
                    print("Move straight")
                    drive.forward(40, 0.4)
                elif line_offset < 0:
                    print("Correcting: slight left")
                    turn_soft_left(45, 0.1)
                else:
                    print("Correcting: slight right")
                    turn_soft_right(45, 0.1)

            elif orientation == "diagonal":
                if line_offset < 0:
                    print("Diagonal left — soft left")
                    turn_soft_left(45, 0.1)
                else:
                    print("Diagonal right — soft right")
                    turn_soft_right(45, 0.1)

        time.sleep(0.05)

except KeyboardInterrupt:
    print("Stopped manually.")

finally:
    release_camera()
    drive.stop_motors()
