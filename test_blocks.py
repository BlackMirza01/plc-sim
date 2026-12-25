from blocks import CTU, R_TRIG, TON


def test_ton_waits_for_preset():
    timer = TON(preset=3)
    assert timer.update(True, 0) is False
    assert timer.update(True, 2.9) is False
    assert timer.update(True, 3) is True


def test_ton_restarts_after_input_drops():
    timer = TON(preset=3)
    timer.update(True, 0)
    timer.update(False, 2)
    assert timer.update(True, 4) is False
    assert timer.update(True, 7) is True


def test_r_trig_is_on_for_one_scan():
    edge = R_TRIG()
    assert edge.update(True) is True
    assert edge.update(True) is False
    assert edge.update(False) is False
    assert edge.update(True) is True


def test_ctu_reaches_preset_and_resets():
    counter = CTU(pv=2)
    counter.update(True, False)
    counter.update(False, False)
    assert counter.update(True, False) is True
    assert counter.cv == 2
    counter.update(False, True)
    assert counter.cv == 0
    assert counter.q is False
