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

    # Emergency stop latches until cleared. Overheat stops the motor, then
    # clears itself after the temperature cools so the run can continue.
    if estop:
        state.fault = True
        state.trip = "estop"
    elif overheat and state.trip != "estop":
        state.fault = True
        state.trip = "overheat"
    elif state.trip == "overheat":
        state.fault = False
        state.trip = ""
    elif clear or reset:
        state.fault = False
        state.trip = ""

    # Seal-in: Start begins the run. Stop and emergency stop end it.
    # Overheat pauses the motor, but the run stays armed.
    state.running = (start or state.running) and not stop and state.trip != "estop"

    # Count each new sensor signal once
    state.box_counter.update(sensor, reset)

    # Full batch: pack for 5 seconds, then reset the counter and carry on
    state.packing = state.box_counter.q
    if state.pack_timer.update(state.packing and state.running, now):
        state.box_counter.update(sensor, reset=True)
        state.packing = False
    state.count = state.box_counter.cv

    # Lamp turns on 3 seconds after Start. The belt waits for the lamp.
    warming = state.running and not state.fault
    state.lamp = state.lamp_timer.update(warming, now)
    state.motor = warming and state.lamp and not state.packing

    return state
