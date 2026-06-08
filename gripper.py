import RPi.GPIO as gpio
import time

# ==============================
# CONFIGURATION
# ==============================
ENB_G = 17   # PWM pin
IN3_G = 4    # Direction 1
IN4_G = 25   # Direction 2
PWM_FREQ = 1000

# ==============================
# SETUP
# ==============================
def setup():
    gpio.setmode(gpio.BCM)
    gpio.setwarnings(False)

    gpio.setup(IN3_G, gpio.OUT)
    gpio.setup(IN4_G, gpio.OUT)
    gpio.setup(ENB_G, gpio.OUT)

    global gripper_pwm

    try:
        gripper_pwm.stop()
    except:
        pass

    gripper_pwm = gpio.PWM(ENB_G, PWM_FREQ)
    gripper_pwm.start(0)  # Motor OFF

    print("Gripper initialized")

# ==============================
# BASIC CONTROL
# ==============================
def stop_gripper():
    gpio.output(IN3_G, False)
    gpio.output(IN4_G, False)
    gripper_pwm.ChangeDutyCycle(0)

def open_gripper(duration=1.8, speed=90):
    gpio.output(IN3_G, True)
    gpio.output(IN4_G, False)
    gripper_pwm.ChangeDutyCycle(speed)

    time.sleep(duration)

    stop_gripper()
    print("Gripper opened")

def close_gripper(duration=1.0, speed=85):
    gpio.output(IN3_G, False)
    gpio.output(IN4_G, True)
    gripper_pwm.ChangeDutyCycle(speed)

    time.sleep(duration)

    stop_gripper()
    print("Gripper closed")

def grab(duration=1.0):
    close_gripper(duration)

# ==============================
# NON-BLOCKING VERSION (ADVANCED)
# ==============================
def run_gripper(direction, speed=70):
    if direction == "open":
        gpio.output(IN3_G, True)
        gpio.output(IN4_G, False)
    elif direction == "close":
        gpio.output(IN3_G, False)
        gpio.output(IN4_G, True)
    else:
        stop_gripper()
        return

    gripper_pwm.ChangeDutyCycle(speed)

# ==============================
# CLEANUP
# ==============================
def cleanup():
    stop_gripper()
    gpio.cleanup()
    print("GPIO cleaned up")

# ==============================
# MAIN TEST
# ==============================
if __name__ == "__main__":
    try:
        setup()

        print("Testing gripper...")
        open_gripper(1.5)
        time.sleep(1)
        close_gripper(1.5)

    except KeyboardInterrupt:
        print("\nInterrupted")

    finally:
        cleanup()