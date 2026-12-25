from dataclasses import dataclass


@dataclass
class MotorTemperature:
    """Heats while the motor runs and trips when it reaches the limit."""

    value: float = 25
    limit: float = 70

    def update(self, motor_on, seconds):
        if motor_on:
            self.value += 1 * seconds
        else:
            self.value = max(25, self.value - 2 * seconds)

    @property
    def hot(self):
        return self.value >= self.limit
