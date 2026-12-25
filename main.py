import time
from logic import new_state, scan

state = new_state()

while True:
    command = input("s=start, p=stop, b=box, r=reset, q=quit: ").strip().lower()
    if command == "q":
        break
    state = scan(state, command, time.monotonic())
    print("Motor:", "ON" if state["motor"] else "OFF")
    print("Lamp:", "ON" if state["lamp"] else "OFF")
    print("Count:", state["count"])


motor = False
motor_started_at = None
lamp = False
count = 0                 # NEW
last_sensor = False       # NEW

while True:
    command = input("s=start, p=stop, b=box, r=reset, q=quit: ").strip().lower()
    if command == "q":
        break

    # 1. Read inputs
    start = command == "s"
    stop = command == "p"
    sensor = command == "b"       # NEW
    reset = command == "r"        # NEW

    # 2. Run logic
    motor = (start or motor) and not stop

    if motor:
        if motor_started_at is None:
            motor_started_at = time.monotonic()
        lamp = time.monotonic() - motor_started_at >= 3
    else:
        motor_started_at = None
        lamp = False

    if sensor and not last_sensor:     # NEW: fill in
        count = count + 1
    if reset:                     # NEW
        count = 0            # NEW: fill in
    last_sensor = sensor          # NEW: fill in

    # 3. Write outputs
    print("Motor:", "ON" if motor else "OFF")
    print("Lamp:", "ON" if lamp else "OFF")
    print("Count:", count)        # NEW