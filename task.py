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
    """
    Check both left and right sides for blocks.
    
    Returns:
        Tuple of (left_blocks, right_blocks)
    """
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
    """
    Move forward approximately distance_cm while scanning for blocks.
    
    Args:
        distance_cm: Distance to move (cm)
        speed: Motor speed (0-100)
        
    Returns:
        Detected blocks if any, None otherwise
    """
    print(f"[MOVE] Moving forward {distance_cm}cm while scanning...")
    steps = int(distance_cm / 1.5)
    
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
    """
    Center on a block using vision tracking.
    
    Args:
        target_color: Color of block to center on ('red' or 'green')
        tolerance: How close offset needs to be
        max_attempts: Max centering attempts
        
    Returns:
        True if centered successfully, False otherwise
    """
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
            turn_angle_left(40, 0.05, 4)
        elif offset > tolerance:
            print(f"[CENTER] Turning right (offset={offset:.2f})")
            turn_angle_right(40, 0.05, 4)
        
        drive.stop_motors()
        time.sleep(0.1)
    
    print(f"[CENTER] Failed to center after {max_attempts} attempts")
    return False


def approach_and_grab_block(target_color):
    """
    Approach and grab a specific colored block using distance and vision.
    
    Args:
        target_color: Color of block to grab ('red' or 'green')
        
    Returns:
        True if grabbed successfully, False otherwise
    """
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
            
            if abs(offset) > 0.35:
                if offset < 0:
                    print("[TRACK] Adjusting left")
                    turn_angle_left(50, 0.005, 3)
                else:
                    print("[TRACK] Adjusting right")
                    turn_angle_right(50, 0.005, 3)

                time.sleep(0.1)
                attempt += 1
                continue
        else:
            print(f"[TRACK] {target_color} not visible, scanning and moving forward...")
            blocks = scan_for_blocks(show=False)
            if blocks:
                for b in blocks:
                    print(f"[APPROACH-SCAN] Block: color={b[0]}, offset={b[1]:.2f}")
            # Keep moving forward to spot the block
            move_forward(50, 0.08)
            attempt += 1
            continue

        # Distance-based movement
        if dist is None:
            print("[APPROACH] Sensor reading failed, moving forward slowly")
            move_forward(35, 0.08)
            attempt += 1
            continue

        print(f"[DISTANCE] {dist:.2f}cm")

        if dist > 24:
            print("[APPROACH] Moving forward toward block")
            move_forward(60, 0.09)

        elif 20 < dist <= 24:
            if not gripper_opened:
                print("[GRIPPER] Opening gripper at 22cm")
                gripper.open_gripper(1.0, speed=90)
                gripper_opened = True
                time.sleep(0.25)
            else:
                print("[APPROACH] Moving steadily toward open gripper")
                move_forward(45, 0.08)

        elif 12 < dist <= 20:
            if not gripper_opened:
                print("[GRIPPER] Opening gripper before close range")
                gripper.open_gripper(1.0, speed=90)
                gripper_opened = True
                time.sleep(0.25)
            print("[APPROACH] Moving carefully toward block")
            move_forward(50, 0.08)

        elif 7 <= dist <= 12:
            if not gripper_opened:
                print("[GRIPPER] Opening gripper for close approach")
                gripper.open_gripper(1.0, speed=90)
                gripper_opened = True
                time.sleep(0.25)
            print("[APPROACH] Final closing distance")
            move_forward(40, 0.07)

        elif 3 <= dist <= 7:
            print(f"[GRAB] Closing gripper at {dist:.2f}cm")
            gripper.close_gripper(1.5)
            time.sleep(0.4)
            print("[GRAB] Block grabbed successfully!")
            return True

        else:
            print(f"[BACKUP] Too close ({dist:.2f}cm), backing up")
            move_backward(35, 0.08)

        time.sleep(0.05)
        attempt += 1

    drive.stop_motors()
    print("[APPROACH] Failed to grab block")
    return False


def grab_and_drop(color='red'):
    """
    Grab a block and drop it at the appropriate drop zone.
    
    Args:
        color: Color of block ('red' or 'green')
    """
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
    
    print("[MOVE] Moving backwards 20cm away from block...")
    move_backward(50, 0.2)  # Approximate 20cm at speed 50
    time.sleep(0.1)
    
    print("[GRAB_DROP] Block dropped and moved away successfully")
    return True


def search_and_target_block(max_distance_cm=25):
    """
    Search for a block by moving forward while scanning.
    
    Args:
        max_distance_cm: How far to search (cm)
        
    Returns:
        Block color if found and grabbed, None otherwise
    """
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
    """
    Comprehensive search sequence: rotate and then move forward.
    
    Returns:
        Target block tuple (color, offset, area) if found, None otherwise
    """
    print("[SEARCH] Starting block search...")

    angle_limit = 60
    start_yaw = imu.update() if imu_available else 0
    tar = None

    # Phase 1: Rotational search
    if imu_available:
        initial_angle = imu.update()
        angle_difference = 0
        
        while angle_difference <= angle_limit and tar is None:
            blocks = scan_for_blocks(show=True)
            tar = select_target(blocks)
            
            turn_angle_left(50, 0.05, 10)
            drive.stop_motors()
            
            angle_turned = imu.update()
            angle_difference = angle_turned - initial_angle
            time.sleep(0.0005)
            
            if tar is not None:
                return tar
    else:
        turn_count = 0
        while turn_count <= 6 and tar is None:  # 6 turns = 60 degrees
            blocks = scan_for_blocks(show=True)
            tar = select_target(blocks)
            
            turn_angle_left(50, 0.05, 10)
            drive.stop_motors()
            turn_count += 1
            time.sleep(0.0005)
            
            if tar is not None:
                return tar
    
    # Phase 2: Forward search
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
