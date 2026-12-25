from logic import State, scan


def test_motor_stays_on_after_start():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 1)
    assert state.lamp is False
    assert state.motor is False
    scan(state, "", 3)
    assert state.lamp is True
    assert state.motor is True


def test_lamp_turns_on_after_3_seconds():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 3)
    assert state.lamp == True


def test_stop_turns_motor_off():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 3)
    assert state.motor == True
    scan(state, "p", 4)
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


def test_reset_clears_fault_after_emergency_stop():
    state = State()
    scan(state, "s", 0)
    scan(state, "e", 1)
    assert state.fault is True
    scan(state, "r", 2)
    assert state.fault is False
    assert state.motor is False
    scan(state, "s", 3)
    scan(state, "", 6)
    assert state.motor is True


def test_emergency_stop_blocks_start_until_cleared():
    state = State()
    scan(state, "s", 0)
    scan(state, "e", 1)
    assert state.motor is False
    scan(state, "s", 2)
    assert state.motor is False
    scan(state, "c", 3)
    assert state.motor is False  # clearing must not restart the motor
    scan(state, "s", 4)
    scan(state, "", 7)
    assert state.motor is True


def fill_batch(state):
    scan(state, "s", 0)
    for i in range(10):
        scan(state, "b", i + 1)
        scan(state, "", i + 1.5)


def test_full_batch_pauses_then_restarts():
    state = State()
    fill_batch(state)
    assert state.packing is True
    assert state.motor is False
    scan(state, "", 20)
    assert state.count == 0
    assert state.motor is True


def test_stop_during_packing_prevents_restart():
    state = State()
    fill_batch(state)
    scan(state, "p", 11)
    scan(state, "", 30)
    assert state.motor is False


def test_batch_size_can_be_changed():
    state = State()
    state.box_counter.pv = 2
    scan(state, "s", 0)
    scan(state, "b", 1)
    scan(state, "", 1.5)
    assert state.packing is False
    scan(state, "b", 2)
    scan(state, "", 2.5)
    assert state.count == 2
    assert state.packing is True
    assert state.motor is False


def test_overheat_stops_the_motor_until_it_cools():
    state = State()
    scan(state, "s", 0)
    scan(state, "", 1, overheat=True)
    assert state.trip == "overheat"
    assert state.motor is False
    scan(state, "", 2, overheat=True)
    assert state.fault is True
    assert state.motor is False
    scan(state, "", 3, overheat=False)
    assert state.fault is False
    assert state.trip == ""
    assert state.motor is False
    scan(state, "", 6, overheat=False)
    assert state.lamp is True
    assert state.motor is True


def test_emergency_stop_survives_overheat():
    state = State()
    scan(state, "s", 0)
    scan(state, "e", 1, overheat=True)
    scan(state, "", 2, overheat=True)
    scan(state, "", 3, overheat=False)
    assert state.trip == "estop"
    assert state.motor is False
