#!/usr/bin/env python3
"""
Standalone motor test - run this to verify all 4 motors work correctly
Tests forward movement and turning capabilities
"""
import time
from sensors import motor_driver as motors

print("\n" + "="*50)
print("MOTOR STANDALONE TEST")
print("="*50)

try:
    print("\n[SETUP] Initializing motors...")
    motors.setup()
    time.sleep(1)

    print("\n[TEST 1] FORWARD - should move robot forward")
    print("Starting... (will run for 2 seconds)")
    motors.forward(50)
    time.sleep(2)
    motors.stop_motors()
    print("Forward test complete. Robot should have moved forward.")
    time.sleep(1)

    print("\n[TEST 2] BACKWARD - should move robot backward")
    print("Starting... (will run for 2 seconds)")
    motors.backward(50)
    time.sleep(2)
    motors.stop_motors()
    print("Backward test complete. Robot should have moved backward.")
    time.sleep(1)

    print("\n[TEST 3] TURN LEFT - should rotate robot left")
    print("Starting... (will run for 1.5 seconds)")
    motors.turn_left(50)
    time.sleep(1.5)
    motors.stop_motors()
    print("Left turn test complete. Robot should have rotated left.")
    time.sleep(1)

    print("\n[TEST 4] TURN RIGHT - should rotate robot right")
    print("Starting... (will run for 1.5 seconds)")
    motors.turn_right(50)
    time.sleep(1.5)
    motors.stop_motors()
    print("Right turn test complete. Robot should have rotated right.")
    time.sleep(1)

    print("\n[TEST 5] RAPID FORWARD/BACKWARD (3 cycles)")
    for i in range(3):
        print(f"  Cycle {i+1}/3 - Forward...")
        motors.forward(60)
        time.sleep(1)
        motors.stop_motors()
        time.sleep(0.5)

        print(f"  Cycle {i+1}/3 - Backward...")
        motors.backward(60)
        time.sleep(1)
        motors.stop_motors()
        time.sleep(0.5)

    print("\n[TEST 6] RAPID TURNING (3 cycles each direction)")
    for i in range(3):
        print(f"  Cycle {i+1}/3 - Left turn...")
        motors.turn_left(60)
        time.sleep(0.8)
        motors.stop_motors()
        time.sleep(0.5)

        print(f"  Cycle {i+1}/3 - Right turn...")
        motors.turn_right(60)
        time.sleep(0.8)
        motors.stop_motors()
        time.sleep(0.5)

    print("\n" + "="*50)
    print("ALL MOTOR TESTS COMPLETE!")
    print("If robot moved smoothly in all directions, motors are working.")
    print("If not, check:")
    print("  1. Motor power connections")
    print("  2. Motor driver wiring")
    print("  3. GPIO pin assignments")
    print("  4. Power supply voltage")
    print("="*50)

except KeyboardInterrupt:
    print("\n[Test interrupted by user]")

finally:
    print("\n[SHUTDOWN] Stopping motors and cleaning up...")
    motors.stop_motors()
    motors.cleanup()
    print("Motor test finished.")