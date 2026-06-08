import RPi.GPIO as gpio
import time

setup_done = False

# FRONT MOTORS
IN1F = 26
IN2F = 21
IN3F = 5
IN4F = 6
ENA_F = 19
ENB_F = 13

# BACK MOTORS
IN1 = 23
IN2 = 24
IN3 = 27
IN4 = 22
ENA = 12
ENB = 18

PWM_FREQ = 250

def setup():
    global setup_done
    gpio.setmode(gpio.BCM)
    gpio.setwarnings(False)

    # Setup pins
    for pin in [IN1F, IN2F, IN3F, IN4F, IN1, IN2, IN3, IN4]:
        gpio.setup(pin, gpio.OUT)

    for pin in [ENA_F, ENB_F, ENA, ENB]:
        gpio.setup(pin, gpio.OUT)

    global back_pwm_left, back_pwm_right
    global front_pwm_left, front_pwm_right

    back_pwm_left = gpio.PWM(ENA, PWM_FREQ)
    back_pwm_right = gpio.PWM(ENB, PWM_FREQ)
    front_pwm_left = gpio.PWM(ENA_F, PWM_FREQ)
    front_pwm_right = gpio.PWM(ENB_F, PWM_FREQ)

    # Start OFF (important fix)
    back_pwm_left.start(0)
    back_pwm_right.start(0)
    front_pwm_left.start(0)
    front_pwm_right.start(0)

    setup_done = True
    print("Motors initialized")

# ==============================
# SPEED
# ==============================
def set_speed(speed):
    back_pwm_left.ChangeDutyCycle(speed)
    back_pwm_right.ChangeDutyCycle(speed)
    front_pwm_left.ChangeDutyCycle(speed)
    front_pwm_right.ChangeDutyCycle(speed)

# ==============================
# STOP
# ==============================
def stop_motors():
    if not setup_done:
        return

    for pin in [IN1, IN2, IN3, IN4, IN1F, IN2F, IN3F, IN4F]:
        gpio.output(pin, False)

    set_speed(0)

# ==============================
# YOUR ORIGINAL LOGIC (UNCHANGED)
# ==============================
def forward_fwl():
    gpio.output(IN1F, False)
    gpio.output(IN2F, True)

def forward_fwr():
    gpio.output(IN3F, False)
    gpio.output(IN4F, True)

def forward_bwl():
    gpio.output(IN1, True)
    gpio.output(IN2, False)

def forward_bwr():
    gpio.output(IN3, True)
    gpio.output(IN4, False)

def backward_fwl():
    gpio.output(IN1F, True)
    gpio.output(IN2F, False)

def backward_fwr():
    gpio.output(IN3F, True)
    gpio.output(IN4F, False)

def backward_bwl():
    gpio.output(IN1, False)
    gpio.output(IN2, True)

def backward_bwr():
    gpio.output(IN3, False)
    gpio.output(IN4, True)

# ==============================
# MOVEMENT (FIXED: AUTO STOP)
# ==============================
def forward(speed, delay=None):
    backward_fwl()
    backward_fwr()
    backward_bwl()
    backward_bwr()

    set_speed(speed)
    if delay is not None:
        time.sleep(delay)
        stop_motors()


def backward(speed, delay=None):
    forward_fwl()
    forward_fwr()
    forward_bwl()
    forward_bwr()

    set_speed(speed)
    if delay is not None:
        time.sleep(delay)
        stop_motors()

def turn_left(speed, delay=None):
    backward_fwl()
    backward_bwl()
    forward_fwr()
    forward_bwr()

    set_speed(speed)
    if delay is not None:
        time.sleep(delay)
        stop_motors()

def turn_right(speed, delay=None):
    forward_fwl()
    forward_bwl()
    backward_fwr()
    backward_bwr()

    set_speed(speed)
    if delay is not None:
        time.sleep(delay)
        stop_motors()

# ==============================
# CLEANUP
# ==============================
def cleanup():
    if not setup_done:
        return

    stop_motors()

    back_pwm_left.stop()
    back_pwm_right.stop()
    front_pwm_left.stop()
    front_pwm_right.stop()

    gpio.cleanup()
    print("GPIO cleaned")

# ==============================
# TEST
# ==============================
if __name__ == "__main__":
    try:
        setup()

        while True:
            turn_left(50, 0.6)
            time.sleep(1)

            turn_right(50, 0.6)
            time.sleep(1)

            break

    except KeyboardInterrupt:
        print("\nStopping motors...")

    finally:
        cleanup()