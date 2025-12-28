from typing import List, Tuple

class PIDController:
    def __init__(self, kp: float = 0.85, ki: float = 0.02, kd: float = 0.25):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.prev_error = 0.0
        self.integral = 0.0

    def update(self, error: float, dt: float = 0.05) -> float:
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        self.prev_error = error
        return max(-1.0, min(1.0, output))


class LineSensor:
    def __init__(self, n: int = 5):
        self.n = n
        self.white = [1.0] * n
        self.black = [0.0] * n

    def calibrate(self):
        self.white = [1.0] * self.n
        self.black = [0.0] * self.n

    def normalize(self, raw: List[float]) -> List[float]:
        return [
            max(0.0, min(1.0, (raw[i] - self.black[i]) / (self.white[i] - self.black[i] + 1e-6)))
            for i in range(self.n)
        ]


class LineFollower:
    def __init__(self):
        self.sensor = LineSensor(5)
        self.pid = PIDController()
        self.running = False
        self.calibrated = False
        self.state = "idle"

    def calibrate(self) -> Tuple[bool, str]:
        self.sensor.calibrate()
        self.calibrated = True
        self.state = "calibrated"
        return True, "Калибровка завершена"

    def start(self) -> Tuple[bool, str]:
        if not self.calibrated:
            return False, "Сначала выполните калибровку"
        self.running = True
        self.state = "following"
        return True, "Следование линии запущено"

    def stop(self) -> Tuple[bool, str]:
        self.running = False
        self.state = "stopped"
        return True, "Остановлено"

    def step(self, raw_values: List[float]) -> Tuple[float, str]:
        if not self.running:
            return 0.0, self.state

        norm = self.sensor.normalize(raw_values)
        # Ошибка: 0 — линия по центру, отриц. — слева, полож. — справа
        position = sum((i - 2) * (1.0 - norm[i]) for i in range(5))
        error = position / 2.0

        correction = self.pid.update(error)

        status = (f"error: {error:+.3f} | correction: {correction:+.3f} | "
                  f"sensors: {[f'{v:.2f}' for v in norm]}")
        return correction, status

    def get_state(self) -> str:
        return self.state