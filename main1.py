"""
Main Module - Robot Autonomous Control
Clean entry point and orchestration only.
All logic delegated to movement.py and task.py
"""
import time
import cv2
from sensors import motor_driver as drive
from sensors import distance, gripper
from task import approach_and_grab_block, grab_and_drop_red, grab_and_drop_green
from vision.detect import scan_for_blocks, select_target


def main():
    """Main autonomous routine: search for blocks and grab them"""
    try:
        print("\n" + "="*50)
        print("   AUTONOMOUS ROUTINE STARTED")
        print("="*50)

        # Initial gripper setup
        print("[SETUP] Closing gripper on start...")
        gripper.close_gripper(1.5)
        time.sleep(0.5)

        print("[SETUP] Ready to search for blocks")
        print("[MOVE] Moving forward and scanning...\n")

        # Main loop: search and grab
        while True:
            blocks = scan_for_blocks(show=False)

            # Prioritise red blocks over green
            red_blocks = [b for b in blocks if b[0] == 'red']
            green_blocks = [b for b in blocks if b[0] == 'green']
            if red_blocks:
                target = max(red_blocks, key=lambda b: b[2])
            elif green_blocks:
                target = max(green_blocks, key=lambda b: b[2])
            else:
                target = None

            if target:
                target_color = target[0]
                print(f"\n[FOUND] Block detected: {target_color}")
                print(f"        Offset: {target[1]:.2f}, Area: {target[2]:.0f}")

                drive.stop_motors()
                time.sleep(0.3)

                print(f"[DROP] Grabbing and dropping {target_color} block...")
                if target_color == 'red':
                    if grab_and_drop_red('red'):
                        print("[SUCCESS] Red block dropped to the left!")
                        print("\n" + "="*50)
                        print("   MISSION COMPLETE!")
                        print("="*50 + "\n")
                        break
                    else:
                        print("[RETRY] Failed, resuming search...")
                        time.sleep(0.5)
                else:
                    if grab_and_drop_green('green'):
                        print("[SUCCESS] Green block dropped to the right!")
                        print("\n" + "="*50)
                        print("   MISSION COMPLETE!")
                        print("="*50 + "\n")
                        break
                    else:
                        print("[RETRY] Failed, resuming search...")
                        time.sleep(0.5)

            # Continue moving forward while searching
            drive.forward(50)
            time.sleep(0.1)
            drive.stop_motors()
            time.sleep(0.05)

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