from dataclasses import dataclass


@dataclass
class MotorTemperature:
    """Heats while the motor runs and trips when it reaches the limit."""

    value: float = 25
    limit: float = 70
    tripped: bool = False

    def update(self, motor_on, seconds):
        if motor_on:
            self.value += 1 * seconds
        else:
            self.value = max(25, self.value - 2 * seconds)

        if self.value >= self.limit:
            self.tripped = True
        elif self.value <= 50:
            self.tripped = False

    @property
    def hot(self):
        return self.tripped
