import time
import mpu6050

class IMUYawTracker:
    def __init__(self, address=0x68, samples=500, alpha=0.9):
        self.sensor = mpu6050.mpu6050(address)

        # Filter strength (0.8–0.98 recommended)
        self.alpha = alpha

        self.bias_z = self._calibrate_gyro_bias(samples)

        self.yaw = 0.0
        self.filtered_z = 0.0

        self.last_time = time.perf_counter()

    # ==============================
    # CALIBRATION
    # ==============================
    def _calibrate_gyro_bias(self, samples):
        print("Calibrating gyro bias... Keep sensor still.")
        bias = 0.0

        for _ in range(samples):
            bias += self.sensor.get_gyro_data()['z']
            time.sleep(0.002)

        bias /= samples
        print(f"Gyro Z bias: {bias:.3f}")
        return bias

    # ==============================
    # UPDATE
    # ==============================
    def update(self):
        current_time = time.perf_counter()
        dt = current_time - self.last_time
        self.last_time = current_time

        gyro_z = self.sensor.get_gyro_data()['z']
        corrected_z = gyro_z - self.bias_z

        # Low-pass filter (reduces noise)
        self.filtered_z = (
            self.alpha * self.filtered_z +
            (1 - self.alpha) * corrected_z
        )

        # Integrate yaw
        self.yaw += self.filtered_z * dt

        # Normalize angle (-180 to 180)
        if self.yaw > 180:
            self.yaw -= 360
        elif self.yaw < -180:
            self.yaw += 360

        return self.yaw

    # ==============================
    def get_yaw(self):
        return self.yaw


# ==============================
# TEST
# ==============================
if __name__ == "__main__":
    imu = IMUYawTracker()

    try:
        while True:
            yaw = imu.update()
            print(f"Yaw: {yaw:.2f}")
            time.sleep(0.01)

    except KeyboardInterrupt:
        print("\nStopped.")