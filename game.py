from flask import Flask, render_template, Response, request
from picamera2 import Picamera2
import cv2
import time

# Motor & Gripper imports
from sensors import motor_driver as motors
from sensors.gripper import open_gripper, close_gripper
from sensors import gripper
gripper.setup()

# Flask setup
app = Flask(__name__)

# Camera setup
picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(main={"size": (640, 480)}))
picam2.start()
time.sleep(2)

# Motor init
motors.setup()

@app.route('/')
def index():
    return render_template('index.html')

def gen_frames():
    while True:
        frame = picam2.capture_array()
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/move', methods=['POST'])
def move():
    direction = request.form.get('direction')
    print(f"Received direction: {direction}")

    if direction == 'forward':
        motors.forward(100, 0.01)
    elif direction == 'backward':
        motors.backward(50, 0.01)
    elif direction == 'left':
        motors.turn_left(50, 0.01)
    elif direction == 'right':
        motors.turn_right(50, 0.01)
    elif direction == 'stop':
        motors.stop_motors()
    elif direction == 'open_claw':
        open_gripper(1.5)
    elif direction == 'close_claw':
        close_gripper(1.5)

    return ('', 204)

@app.route('/shutdown')
def shutdown():
    motors.stop_motors()
    motors.cleanup()
    return "Shutdown complete."

if __name__ == '__main__':
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    finally:
        motors.stop_motors()
        motors.cleanup()
