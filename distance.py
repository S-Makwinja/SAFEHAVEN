import RPi.GPIO as GPIO
import time

# ==============================
# CONFIGURATION
# ==============================
TRIG_PIN = 16
ECHO_PIN = 20
SPEED_OF_SOUND = 34300  # cm/s

# ==============================
# SETUP
# ==============================
def setup():
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)

    GPIO.setup(TRIG_PIN, GPIO.OUT)
    GPIO.setup(ECHO_PIN, GPIO.IN)

    GPIO.output(TRIG_PIN, GPIO.LOW)
    time.sleep(0.1)

    print("HC-SR04 Distance Sensor Initialized")

# ==============================
# SINGLE DISTANCE MEASUREMENT
# ==============================
def get_distance():
    try:
        # Ensure clean trigger pulse
        GPIO.output(TRIG_PIN, GPIO.LOW)
        time.sleep(0.0002)

        # Send 10µs pulse
        GPIO.output(TRIG_PIN, GPIO.HIGH)
        time.sleep(0.00001)
        GPIO.output(TRIG_PIN, GPIO.LOW)

        # Wait for echo to go HIGH
        start_time = time.perf_counter()
        timeout = start_time + 0.05  # 50 ms timeout

        while GPIO.input(ECHO_PIN) == 0:
            start_time = time.perf_counter()
            if start_time > timeout:
                return None

        # Wait for echo to go LOW
        end_time = time.perf_counter()
        timeout = end_time + 0.05

        while GPIO.input(ECHO_PIN) == 1:
            end_time = time.perf_counter()
            if end_time > timeout:
                return None

        # Calculate distance
        pulse_duration = end_time - start_time
        distance = (pulse_duration * SPEED_OF_SOUND) / 2

        return round(distance, 2)

    except Exception as e:
        print("Error reading sensor:", e)
        return None

# ==============================
# AVERAGE DISTANCE (STABLE)
# ==============================
def get_average_distance(samples=5):
    readings = []

    for _ in range(samples):
        d = get_distance()
        if d is not None:
            readings.append(d)
        time.sleep(0.05)

    if readings:
        return round(sum(readings) / len(readings), 2)
    else:
        return None

# ==============================
# CLEANUP
# ==============================
def cleanup():
    GPIO.cleanup()
    print("GPIO Cleaned Up")

# ==============================
# MAIN LOOP
# ==============================
if __name__ == "__main__":
    setup()

    try:
        while True:
            distance = get_average_distance()

            if distance is not None:
                print(f"Distance: {distance} cm")
            else:
                print("Out of range / Measurement failed")

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nProgram stopped by user")

    finally:
        cleanup()