"""
Main Module - Robot Autonomous Control
Clean entry point and orchestration only.
All logic delegated to movement.py and task.py
"""
import time
import cv2
from sensors import motor_driver as drive
from sensors import distance, gripper
from movement import move_backward, move_forward, turn_angle_left, turn_angle_right
from task import approach_and_grab_block
from vision.detect import scan_for_blocks


def drop_red_sequence():
    """After grabbing red: turn 360, walk 20cm, turn left, walk 20cm, drop, back 20cm."""
    print("[DROP-RED] Starting red drop sequence...")

    print("[DROP-RED] Turning 360 degrees...")
    turn_angle_left(50, 0.03, 360)
    time.sleep(0.2)

    print("[DROP-RED] Walking forward 20cm...")
    move_forward(55, 1.2)
    time.sleep(0.2)

    print("[DROP-RED] Turning left 90 degrees...")
    turn_angle_left(50, 0.03, 90)
    time.sleep(0.2)

    print("[DROP-RED] Walking forward 20cm...")
    move_forward(55, 1.2)
    time.sleep(0.2)

    print("[DROP-RED] Dropping block...")
    gripper.open_gripper(1.0, speed=90)
    time.sleep(0.3)

    print("[DROP-RED] Moving 20cm away from block...")
    move_backward(55, 1.2)
    time.sleep(0.2)

    print("[DROP-RED] Red drop sequence complete!")


def drop_green_sequence():
    """After grabbing green: turn 360, walk 20cm, turn right, walk 20cm, drop, back 20cm."""
    print("[DROP-GREEN] Starting green drop sequence...")

    print("[DROP-GREEN] Turning 360 degrees...")
    turn_angle_left(50, 0.03, 360)
    time.sleep(0.2)

    print("[DROP-GREEN] Walking forward 20cm...")
    move_forward(55, 1.2)
    time.sleep(0.2)

    print("[DROP-GREEN] Turning right 90 degrees...")
    turn_angle_right(50, 0.03, 90)
    time.sleep(0.2)

    print("[DROP-GREEN] Walking forward 20cm...")
    move_forward(55, 1.2)
    time.sleep(0.2)

    print("[DROP-GREEN] Dropping block...")
    gripper.open_gripper(1.0, speed=90)
    time.sleep(0.3)

    print("[DROP-GREEN] Moving 20cm away from block...")
    move_backward(55, 1.2)
    time.sleep(0.2)

    print("[DROP-GREEN] Green drop sequence complete!")


def main():
    """Main autonomous routine: search, grab, drop sequence, repeat."""
    try:
        print("\n" + "="*50)
        print("   AUTONOMOUS ROUTINE STARTED")
        print("="*50)

        # Initial gripper setup
        print("[SETUP] Closing gripper on start...")
        gripper.close_gripper(1.5)
        time.sleep(0.5)
        print("[SETUP] Ready to search for blocks\n")

        no_block_count = 0
        max_no_block = 50

        while True:
            blocks = scan_for_blocks(show=False)

            # Prioritise red over green
            red_blocks = [b for b in blocks if b[0] == 'red']
            green_blocks = [b for b in blocks if b[0] == 'green']

            if red_blocks:
                target = max(red_blocks, key=lambda b: b[2])
            elif green_blocks:
                target = max(green_blocks, key=lambda b: b[2])
            else:
                target = None

            if target:
                no_block_count = 0
                target_color = target[0]
                print(f"\n[FOUND] Block detected: {target_color}")
                print(f"        Offset: {target[1]:.2f}, Area: {target[2]:.0f}")

                drive.stop_motors()
                time.sleep(0.3)

                print(f"[GRAB] Approaching and grabbing {target_color} block...")
                if approach_and_grab_block(target_color):
                    print(f"[SUCCESS] {target_color} block grabbed!")

                    if target_color == 'red':
                        drop_red_sequence()
                    else:
                        drop_green_sequence()

                    print("[RESTART] Turning 360 to restart search...")
                    turn_angle_left(50, 0.03, 360)
                    time.sleep(0.3)
                    print("[RESTART] Resuming block search...\n")

                else:
                    print("[RETRY] Failed to grab, resuming search...")
                    time.sleep(0.5)

            else:
                no_block_count += 1
                print(f"[SEARCH] No block found ({no_block_count}/{max_no_block})...")

                if no_block_count >= max_no_block:
                    print("\n[DONE] No more blocks detected. All done!")
                    break

                # Move forward slowly while searching
                drive.forward(50)
                time.sleep(0.3)
                drive.stop_motors()
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\n[INTERRUPT] Program stopped by user")
        raise
    except Exception as e:
        print(f"\n[ERROR] Runtime error: {e}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    setup_success = False

    try:
        print("[INIT] Initializing systems...")
        gripper.setup()
        drive.setup()
        distance.setup()
        setup_success = True
        print("[INIT] All systems ready\n")

        main()

    except KeyboardInterrupt:
        print("Execution interrupted by user")

    finally:
        print("\n[CLEANUP] Shutting down systems...")
        if setup_success:
            drive.stop_motors()
            drive.cleanup()
            distance.cleanup()
            cv2.destroyAllWindows()
            print("[CLEANUP] All systems shut down")