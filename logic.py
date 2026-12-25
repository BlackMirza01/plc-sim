from dataclasses import dataclass, field

from blocks import CTU, TON


@dataclass
class State:
    motor: bool = False
    lamp: bool = False
    count: int = 0
    fault: bool = False
    trip: str = ""
    running: bool = False
    packing: bool = False
    lamp_timer: TON = field(default_factory=lambda: TON(preset=3))
    pack_timer: TON = field(default_factory=lambda: TON(preset=5))
    box_counter: CTU = field(default_factory=lambda: CTU(pv=10))


def scan(state, command, now, sensor=False, overheat=False):
    start = command == "s"
    stop = command == "p"
    sensor = sensor or command == "b"
    reset = command == "r"
    estop = command == "e"
    clear = command == "c"

    # Emergency stop and overheat latch a fault until it is cleared or reset.
    # A hot motor cannot be cleared until it cools below the limit.
    if estop:
        state.fault = True
        state.trip = "estop"
    elif overheat:
        state.fault = True
        state.trip = "overheat"
    elif clear or reset:
        state.fault = False
        state.trip = ""

    # Seal-in: Start begins the run, Stop and faults win
    state.running = (start or state.running) and not stop and not state.fault

    # Count each new sensor signal once
    state.box_counter.update(sensor, reset)

    # Full batch: pack for 5 seconds, then reset the counter and carry on
    state.packing = state.box_counter.q
    if state.pack_timer.update(state.packing and state.running, now):
        state.box_counter.update(sensor, reset=True)
        state.packing = False
    state.count = state.box_counter.cv

    # The belt motor pauses while the batch is packed
    state.motor = state.running and not state.packing

    # Lamp turns on after the motor has run for 3 seconds
    state.lamp = state.lamp_timer.update(state.motor, now)

    return state
