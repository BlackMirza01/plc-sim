from dataclasses import dataclass, field

from blocks import CTU, TON


@dataclass
class State:
    motor: bool = False
    lamp: bool = False
    count: int = 0
    fault: bool = False
    lamp_timer: TON = field(default_factory=lambda: TON(preset=3))
    box_counter: CTU = field(default_factory=lambda: CTU(pv=10))


def scan(state, command, now, sensor=False):
    start = command == "s"
    stop = command == "p"
    sensor = sensor or command == "b"
    reset = command == "r"
    estop = command == "e"
    clear = command == "c"

    # Emergency stop latches a fault until it is cleared or reset
    if estop:
        state.fault = True
    elif clear or reset:
        state.fault = False

    # Motor seal-in: Start turns it on, Stop and faults win
    state.motor = (start or state.motor) and not stop and not state.fault

    # Lamp turns on after the motor has run for 3 seconds
    state.lamp = state.lamp_timer.update(state.motor, now)

    # Count each new sensor signal once
    state.box_counter.update(sensor, reset)
    state.count = state.box_counter.cv

    return state
