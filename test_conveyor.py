from conveyor import Conveyor
from logic import State, scan


def test_box_moves_only_when_motor_is_on():
    belt = Conveyor()
    belt.update(False, 1)
    assert belt.position == 0
    belt.update(True, 1)
    assert belt.position == 25


def test_each_pass_is_counted_once():
    state = State()
    belt = Conveyor()
    scan(state, "s", 0)
    for tick in range(1, 111):  # 3 seconds warmup, then the box passes twice
        belt.update(state.motor, 0.1)
        scan(state, "", tick * 0.1, sensor=belt.sensor)
    assert state.count == 2
