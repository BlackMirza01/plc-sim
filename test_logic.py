from logic import State, scan


def test_motor_stays_on_after_start():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 1)
    assert state.motor == True


def test_lamp_turns_on_after_3_seconds():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 3)
    assert state.lamp == True


def test_stop_turns_motor_off():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 1)
    assert state.motor == True
    scan(state, "p", 2)
    assert state.motor == False


def test_one_box_is_counted_once():
    state = State()
    scan(state, "b", 0)
    assert state.count == 1
    scan(state, "b", 1)
    assert state.count == 1


def test_reset_clears_count():
    state = State()
    scan(state, "b", 0)
    scan(state, "r", 1)
    assert state.count == 0
