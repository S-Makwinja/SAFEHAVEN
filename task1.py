"""
Task Module
Handles search, tracking, approach and grab operations
"""
import time
from vision.detect import scan_for_blocks, select_target, track_target
from sensors import motor_driver as drive
from sensors import distance, gripper
from movement import turn_angle_left, turn_angle_right, move_forward, move_backward, imu_available, imu


def check_left_right_for_blocks():
    print("[CHECK] Scanning left and right for blocks...")

    if imu_available:
        current_angle = imu.update()
        print(f"[ANGLE] Current angle: {current_angle:.2f}°")

    blocks = scan_for_blocks(show=False)

    left_blocks = [b for b in blocks if b[0] == 'red' and b[1] < 0]
    right_blocks = [b for b in blocks if b[0] == 'green' and b[1] > 0]

    print(f"[CHECK] Left (red): {len(left_blocks)}, Right (green): {len(right_blocks)}")

    if not left_blocks and not right_blocks:
        print("[CHECK] No blocks detected")

    return left_blocks, right_blocks


def move_forward_cm(distance_cm=20, speed=55):
    print(f"[MOVE] Moving forward {distance_cm}cm while scanning...")
    steps = int(distance_cm / 1.5)
    blocks = []

    for step in range(steps):
        blocks = scan_for_blocks(show=False)
        if blocks:
            for b in blocks:
                print(f"[SCAN-MOVE] Block: color={b[0]}, offset={b[1]:.2f}, area={b[2]:.0f}")

        move_forward(speed, 0.08)
        time.sleep(0.03)

    print("[MOVE] Forward movement complete")
    return blocks


def center_on_block(target_color, tolerance=30, max_attempts=12):
    print(f"[CENTER] Centering on {target_color} block...")

    for attempt in range(max_attempts):
        blocks = scan_for_blocks(show=False)
        current_blocks = [b for b in blocks if b[0] == target_color]

        if not current_blocks:
            print(f"[CENTER] {target_color} block lost after {attempt} attempts")
            return False

        _, offset = track_target(target_color, show=False)
        print(f"[CENTER] Attempt {attempt + 1}: offset = {offset:.2f}")

        if abs(offset) <= tolerance:
            print(f"[CENTER] {target_color} block centered!")
            drive.stop_motors()
            time.sleep(0.2)
            return True

        if offset < -tolerance:
            print(f"[CENTER] Turning left (offset={offset:.2f})")
            turn_angle_right(40, 0.05, 4)
        elif offset > tolerance:
            print(f"[CENTER] Turning right (offset={offset:.2f})")
            turn_angle_left(40, 0.05, 4)

        drive.stop_motors()
        time.sleep(0.1)

    print(f"[CENTER] Failed to center after {max_attempts} attempts")
    return False


def approach_and_grab_block(target_color):
    print(f"[APPROACH] Approaching {target_color} block...")
    gripper_opened = False
    attempt = 0
    max_attempts = 120

    while attempt < max_attempts:
        dist = distance.get_distance()

        # Track target block visually
        block_color, offset = track_target(target_color, show=False)

        if block_color == target_color:
            print(f"[TRACK] {target_color} offset={offset:.2f}")

            # Check distance first — grab if close enough
            if dist is not None:
                print(f"[DISTANCE] {dist:.2f}cm")

                if 3 <= dist <= 7:
                    if abs(offset) <= 0.35:
                        print(f"[GRAB] Closing gripper at {dist:.2f}cm")
                        gripper.close_gripper(1.5)
                        time.sleep(0.4)
                        print("[GRAB] Block grabbed successfully!")
                        return True
                    else:
                        print(f"[TRACK] Not centered (offset={offset:.2f}), adjusting...")
                        if offset < 0:
                            turn_angle_right(50, 0.005, 3)
                        else:
                            turn_angle_left(50, 0.005, 3)  
                    

                elif dist <= 12 and not gripper_opened:
                    print("[GRIPPER] Opening gripper for close approach")
                    gripper.open_gripper(1.0, speed=90)
                    gripper_opened = True
                    time.sleep(0.25)

                elif dist < 3:
                    print(f"[BACKUP] Too close, opening gripper and backing up")
                    gripper.open_gripper(1.0, speed=90)
                    gripper_opened = True
                    move_backward(35, 0.08)
                    time.sleep(0.2)
                    move_forward(30, 0.08)
                    attempt += 1
                    continue

            # Handle alignment and forward movement
            if abs(offset) > 0.35:
                if offset < 0:
                    print("[TRACK] Adjusting left")
                    turn_angle_right(50, 0.005, 3)
                else:
                    print("[TRACK] Adjusting right")
                    turn_angle_left(50, 0.005, 3)
            else:
                print("[TRACK] Centered, moving forward")
                move_forward(50, 0.08)

            time.sleep(0.1)
            attempt += 1
            continue

        else:
            print(f"[TRACK] {target_color} not visible, scanning and moving forward...")

            # Check distance even if block not visible
            if dist is not None:
                print(f"[DISTANCE] {dist:.2f}cm")

                if 3 <= dist <= 7:
                    print(f"[GRAB] Closing gripper at {dist:.2f}cm")
                    gripper.close_gripper(1.5)
                    time.sleep(0.4)
                    print("[GRAB] Block grabbed successfully!")
                    return True

                elif dist <= 12 and not gripper_opened:
                    print("[GRIPPER] Opening gripper for close approach")
                    gripper.open_gripper(1.0, speed=90)
                    gripper_opened = True
                    time.sleep(0.25)

                elif dist < 3:
                    print(f"[BACKUP] Too close, backing up")
                    gripper.open_gripper(1.0, speed=90)
                    gripper_opened = True
                    move_backward(35, 0.08)
                    time.sleep(0.2)
                    move_forward(30, 0.08)
                    attempt += 1
                    continue

            blocks = scan_for_blocks(show=False)
            if blocks:
                for b in blocks:
                    print(f"[APPROACH-SCAN] Block: color={b[0]}, offset={b[1]:.2f}")
            move_forward(50, 0.08)
            attempt += 1
            continue

    drive.stop_motors()
    print("[APPROACH] Failed to grab block")
    return False


def grab_and_drop_red(color='red'):
    print("[GRAB_DROP] Starting grab and drop sequence...")

    if not approach_and_grab_block(color):
        print("[GRAB_DROP] Failed to grab block")
        return False

    time.sleep(0.2)

    print("[TURN] Turning left to drop block...")
    turn_angle_left(50, 0.03, 90)
    time.sleep(0.1)

    print("[RELEASE] Opening gripper to release block...")
    gripper.open_gripper(0.8)
    time.sleep(0.1)

    print("[MOVE] Moving backwards away from block...")
    move_backward(50, 0.2)
    time.sleep(0.1)

    print("[GRAB_DROP] Block dropped and moved away successfully")
    return True


def grab_and_drop_green(color='green'):
    print("[GRAB_DROP] Starting grab and drop sequence...")

    if not approach_and_grab_block(color):
        print("[GRAB_DROP] Failed to grab block")
        return False

    time.sleep(0.2)

    print("[TURN] Turning right to drop block...")
    turn_angle_right(50, 0.03, 90)
    time.sleep(0.1)

    print("[RELEASE] Opening gripper to release block...")
    gripper.open_gripper(0.8)
    time.sleep(0.1)

    print("[MOVE] Moving backwards away from block...")
    move_backward(50, 0.2)
    time.sleep(0.1)

    print("[GRAB_DROP] Block dropped and moved away successfully")
    return True


def search_and_target_block(max_distance_cm=25):
    print(f"[SEARCH] Moving forward {max_distance_cm}cm while scanning...")
    steps = int(max_distance_cm / 1.5)

    for step in range(steps):
        blocks = scan_for_blocks(show=False)
        if blocks:
            target = select_target(blocks)
            print(f"[SEARCH] Block detected: color={target[0]}, offset={target[1]:.2f}")

            if center_on_block(target[0], tolerance=25, max_attempts=10):
                print("[SEARCH] Block centered, beginning approach...")
                if approach_and_grab_block(target[0]):
                    return target[0]
                print("[SEARCH] Approach failed, continuing...")

        print(f"[SEARCH] Step {step+1}/{steps}: Moving forward...")
        move_forward(60, 0.08)
        time.sleep(0.04)

    drive.stop_motors()
    print("[SEARCH] Finished without grabbing a block")
    return None


def search_sequence():
    print("[SEARCH] Starting block search...")

    angle_limit = 60
    tar = None

    if imu_available:
        initial_angle = imu.update()
        angle_difference = 0

        while angle_difference <= angle_limit and tar is None:
            blocks = scan_for_blocks(show=True)
            tar = select_target(blocks)

            turn_angle_left(50, 0.05, 10)
            drive.stop_motors()

            angle_difference = imu.update() - initial_angle
            time.sleep(0.0005)

            if tar is not None:
                return tar
    else:
        turn_count = 0
        while turn_count <= 6 and tar is None:
            blocks = scan_for_blocks(show=True)
            tar = select_target(blocks)

            turn_angle_left(50, 0.05, 10)
            drive.stop_motors()
            turn_count += 1
            time.sleep(0.0005)

            if tar is not None:
                return tar

    distance_moved = 0
    while distance_moved <= 20 and tar is None:
        blocks = scan_for_blocks(show=True)
        tar = select_target(blocks)

        move_forward(50, 0.0005)
        time.sleep(0.0005)
        distance_moved += 1

        if tar is not None:
            return tar

    print("[SEARCH] No block found")
    return None