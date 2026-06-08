"""
Movement Control Module
Handles all robot movement operations (turning, forward, backward)
"""
import time
from sensors.imu import IMUYawTracker
from sensors import motor_driver as drive

# Global IMU instance
try:
    imu = IMUYawTracker()
    imu_available = True
except Exception as e:
    print(f"IMU not available: {e}")
    imu = None
    imu_available = False


def turn_angle_left(speed, delay, angle_turned):
    """
    Turn left by a specific angle using IMU or time-based fallback.
    
    Args:
        speed: Motor speed (0-100)
        delay: Delay between motor commands
        angle_turned: Target angle in degrees
    """
    if imu_available:
        start_yaw = imu.update()
        target_yaw = start_yaw + angle_turned
        print(f"[TURN] Left to {target_yaw:.2f}°")

        drive.turn_left(speed)
        while True:
            current_yaw = imu.update()
            if current_yaw >= target_yaw:
                break
            time.sleep(0.005)

        drive.stop_motors()
    else:
        # Fallback: turn for a fixed time based on angle
        turn_time = angle_turned / 90.0 * 1.0
        start_time = time.time()

        drive.turn_left(speed)
        while time.time() - start_time < turn_time:
            time.sleep(0.005)

        drive.stop_motors()


def turn_angle_right(speed, delay, angle_turned):
    """
    Turn right by a specific angle using IMU or time-based fallback.
    
    Args:
        speed: Motor speed (0-100)
        delay: Delay between motor commands
        angle_turned: Target angle in degrees
    """
    if imu_available:
        start_yaw = imu.update()
        target_yaw = start_yaw - angle_turned
        print(f"[TURN] Right to {target_yaw:.2f}°")

        drive.turn_right(speed)
        while True:
            current_yaw = imu.update()
            if current_yaw <= target_yaw:
                break
            time.sleep(0.005)

        drive.stop_motors()
    else:
        # Fallback: turn for a fixed time based on angle
        turn_time = angle_turned / 90.0 * 1.0
        start_time = time.time()

        drive.turn_right(speed)
        while time.time() - start_time < turn_time:
            time.sleep(0.005)

        drive.stop_motors()


def move_forward(speed=80, duration=0.14):
    """
    Move forward for a specific duration.
    
    Args:
        speed: Motor speed (0-100)
        duration: How long to move (seconds)
    """
    drive.forward(speed, duration)


def move_backward(speed=80, duration=0.14):
    """
    Move backward for a specific duration.
    
    Args:
        speed: Motor speed (0-100)
        duration: How long to move (seconds)
    """
    drive.backward(speed, duration)


def forward_until_distance(target_distance_cm=15, speed=80, sensor_func=None):
    """
    Move forward until reaching a target distance (using distance sensor).
    
    Args:
        target_distance_cm: Stop when distance is below this (cm)
        speed: Motor speed (0-100)
        sensor_func: Distance sensor function to call
        
    Returns:
        True if target reached, False on sensor failure
    """
    if sensor_func is None:
        return False
        
    print("[MOVE] Approaching object using distance sensor...")
    max_attempts = 200
    attempts = 0

    while attempts < max_attempts:
        dist = sensor_func()

        if dist is None:
            print("[WARN] Sensor failure → moving slowly")
            drive.forward(speed)
            attempts += 1
            time.sleep(0.05)
            continue

        print(f"[DIST] {dist:.2f} cm")

        if dist > target_distance_cm:
            drive.forward(speed)
        else:
            print(f"[STOP] Target distance reached: {dist:.2f} cm")
            drive.stop_motors()
            return True

        attempts += 1
        time.sleep(0.05)

    print(f"[STOP] Max attempts reached without hitting target distance")
    drive.stop_motors()
    return False
