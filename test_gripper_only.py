#!/usr/bin/env python3
"""
Standalone gripper test - run this to verify gripper works correctly
"""
import time
import sensors.gripper as gripper

print("\n" + "="*50)
print("GRIPPER STANDALONE TEST")
print("="*50)

try:
    print("\n[SETUP] Initializing gripper...")
    gripper.setup()
    time.sleep(1)
    
    print("\n[TEST 1] OPEN GRIPPER - should move fingers out")
    print("Starting... (will take 2 seconds)")
    gripper.open_gripper(duration=2.0, speed=100)
    print("Open complete. Waiting 2 seconds...")
    time.sleep(2)
    
    print("\n[TEST 2] CLOSE GRIPPER - should move fingers in")
    print("Starting... (will take 2 seconds)")
    gripper.close_gripper(duration=2.0, speed=100)
    print("Close complete. Waiting 2 seconds...")
    time.sleep(2)
    
    print("\n[TEST 3] RAPID OPEN/CLOSE (5 times)")
    for i in range(5):
        print(f"  Cycle {i+1}/5 - Opening...")
        gripper.open_gripper(duration=1.0, speed=100)
        time.sleep(0.5)
        print(f"  Cycle {i+1}/5 - Closing...")
        gripper.close_gripper(duration=1.0, speed=100)
        time.sleep(0.5)
    
    print("\n[TEST 4] CONTINUOUS GRIP TEST")
    print("Starting continuous close for 3 seconds...")
    gripper.run_gripper("close", speed=100)
    time.sleep(3)
    gripper.stop_gripper()
    print("Stopped. Gripper should hold position.")
    time.sleep(2)
    
    print("\n" + "="*50)
    print("ALL TESTS COMPLETE!")
    print("If gripper moved smoothly, hardware is working.")
    print("If not, check:")
    print("  1. Motor power connections")
    print("  2. GPIO pins (4, 17, 25)")
    print("  3. Motor direction (may need to swap IN3_G and IN4_G)")
    print("="*50 + "\n")

except KeyboardInterrupt:
    print("\n\n[INTERRUPTED] Stopping gripper...")
    gripper.stop_gripper()

except Exception as e:
    print(f"\n\n[ERROR] {e}")
    import traceback
    traceback.print_exc()

finally:
    print("[CLEANUP] Releasing GPIO...")
    gripper.cleanup()
