from dataclasses import dataclass

LENGTH = 100            # belt length in percent
SENSOR_START = 45       # the sensor sees the box between these two points
SENSOR_END = 55


@dataclass
class Conveyor:
    """The simulated machine: one box travelling along a belt."""

    speed: float = 25       # percent of the belt per second
    position: float = 0

    def update(self, motor_on, seconds):
        if motor_on:
            self.position = (self.position + self.speed * seconds) % LENGTH

    @property
    def sensor(self):
        return SENSOR_START <= self.position < SENSOR_END
