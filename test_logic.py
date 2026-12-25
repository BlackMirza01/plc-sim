from logic import new_state, scan


def test_motor_stays_on_after_start():
    state = new_state()
    scan(state, "s", 0)
    scan(state, "", 1)
    assert state["motor"] == True


def test_lamp_turns_on_after_3_seconds():
    state = new_state()
    scan(state, "s", 0)
    scan(state, "", 3)
    assert state["lamp"] == True


def test_stop_turns_motor_off():
    state = new_state()
    scan(state, "s", 0)
    scan(state, "", 1)
    assert state["motor"] == True
    scan(state, "p", 2)
    assert state["motor"] == False

def test_one_box_is_counted_once():
    state = new_state()
    scan(state, "b", 0)
    assert state["count"] == 1
    scan(state, "b", 1)
    assert state["count"] == 1