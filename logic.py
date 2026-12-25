def new_state():
    return {
        "motor": False,
        "motor_started_at": None,
        "lamp": False,
        "count": 0,
        "last_sensor": False,
    }


def scan(state, command, now):
    start = command == "s"
    stop = command == "p"
    sensor = command == "b"
    reset = command == "r"

    # Motor seal-in: Start turns it on, Stop wins
    state["motor"] = (start or state["motor"]) and not stop

    # Lamp turns on after the motor has run for 3 seconds
    if state["motor"]:
        if state["motor_started_at"] is None:
            state["motor_started_at"] = now
        state["lamp"] = now - state["motor_started_at"] >= 3
    else:
        state["motor_started_at"] = None
        state["lamp"] = False

    # Count each new sensor signal once
    if sensor and not state["last_sensor"]:
        state["count"] = state["count"] + 1
    if reset:
        state["count"] = 0
    state["last_sensor"] = sensor

    return state
