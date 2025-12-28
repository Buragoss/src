
from typing import List, Tuple   

from .line_model import LineFollower


class RobotAdapter:
    def __init__(self):
        self.robot = LineFollower()

    def calibrate(self) -> Tuple[bool, str]:
        return self.robot.calibrate()

    def start(self) -> Tuple[bool, str]:
        return self.robot.start()

    def stop(self) -> Tuple[bool, str]:
        return self.robot.stop()

    def step(self, measurements: List[float]) -> Tuple[float, str]:
        return self.robot.step(measurements)

    def get_state(self) -> str:
        return self.robot.get_state()