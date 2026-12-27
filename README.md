# Mini PLC simulator

This project is a pretend factory machine. Your computer acts as a **PLC** (programmable logic controller): a small industrial computer that reads buttons and sensors, then turns a motor and a lamp on or off.

A real PLC repeats the same cycle forever: read inputs, run the rules, set outputs. That cycle is called a **scan**.

## The machine

1. **Start** turns the motor on. The motor stays on after you let go of the button.
2. A **lamp** turns on **3 seconds** after Start, then the motor runs.
3. **Stop** turns the motor off. The lamp turns off too.
4. A box moves along a **conveyor** and a **box sensor** counts it. One box is counted once, even if the sensor stays on.
5. **Reset count** sets the box count back to 0 and clears a fault.
6. **Emergency stop** latches a fault. The fault box shows **FAULT** and blinks. The motor cannot run until you **reset** or **clear** the fault, and you still have to press Start again.

## Batch cycle

After **10 boxes** the belt stops to "pack" for 5 seconds, then the count returns to 0 and the belt starts again by itself. Stop or Emergency stop during packing cancels the run.

## Motor overload

The simulated motor heats by 1 °C per second while running and cools by 2 °C per second when stopped. At **70 °C** it trips an overheat fault. The page shows **COOL** while it cools, and once it reaches **50 °C** the fault clears and the line restarts by itself.

After **Start**, the lamp turns on after 3 seconds and only then does the belt move.

To start everything with one click on Windows, double-click `run.bat`. Tests run automatically on GitHub after every push.

You can also set the batch size (1 to 20 boxes) on the web page.

## The files

| File | What it is |
|---|---|
| `thermal.py` | The simulated motor temperature |
| `blocks.py` | Small pieces copied from real PLC language: a timer (`TON`), an edge detector (`R_TRIG`), and a counter (`CTU`) |
| `logic.py` | The actual PLC program: when the motor, lamp, count, and fault change |
| `main.py` | A text version in the terminal |
| `conveyor.py` | The simulated belt, box and sensor |
| `web.py` + `index.html` | The same PLC with buttons in a web page |
| `test_logic.py` | Checks that the rules still work |

`logic.py` is the heart. Everything else only talks to it.

## What the rules do

`State` in `logic.py` is the machine's memory:

- `motor` — on or off
- `lamp` — on or off
- `count` — how many boxes
- `fault` — emergency stop is latched

Then `scan()` runs one cycle.

**Motor.** Start turns it on. After that, it stays on because of this line:

```python
state.running = (start or state.running) and not stop and not state.fault
```

Keep the machine running if Start was just pressed **or** it was already on, and Stop is not pressed, and there is no fault. The "it was already on" part is called a **seal-in** or **latch**.

**Lamp.** A `TON` timer with `preset=3` waits 3 seconds after Start. When the lamp comes on, the motor starts. Stop or a fault resets the timer and the lamp goes off.

**Boxes.** A `CTU` counter only adds 1 when the sensor goes from off to on. Holding "box" does not keep adding. Reset puts the count back to 0. The screen shows the count (`cv`).

**Emergency stop.** Pressing it sets `fault` to true. Start cannot turn the motor on until you clear or reset the fault. On the web page, the fault box then shows **FAULT** and blinks until the fault is cleared.

## Run the terminal version

    python main.py

Commands: `s` start, `p` stop, `b` box, `r` reset, `e` emergency stop, `c` clear fault, `q` quit. Press Enter with no letter for the next scan. That empty scan is how the 3-second lamp timer can finish.

## Run the web page

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m uvicorn web:app --port 8001

Then open `http://127.0.0.1:8001`.

`uvicorn` is a web server. FastAPI in `web.py` serves:

- `/` — the page (`index.html`)
- `POST /command/start` — you clicked Start
- `GET /state` — motor, lamp, count, and fault right now

The web version scans every **0.1 seconds**, like a real PLC. Button clicks wait in a list until the next scan. The page asks for `/state` every 0.1 seconds and updates the colors. The many `GET /state` lines in the terminal are the browser checking the machine over and over.

If you change `web.py` or `logic.py`, stop the server with `Ctrl+C` and start it again. The page file can update on refresh. Python is loaded only when the server starts.

## Try it on the page

1. Click **Start**. The status shows **Warming up**.
2. Wait 3 seconds. Lamp and motor should go green.
3. Watch the box move. Count goes up by 1 each time it passes the sensor.
4. Click **Stop**. Motor and lamp go off.
5. Click **Emergency stop**, then **Start**. The fault box shows **FAULT** and blinks. Motor should stay off.
6. Click **Reset count** or **Clear fault**. Blinking stops and the box returns to **Fault: NONE**.
7. Click **Start**. Motor can run again.

## Test

    python -m pip install -r requirements.txt
    python -m pytest -v

The tests press the same imaginary buttons and check the results:

- after Start, the motor stays on
- after 3 seconds, the lamp is on
- Stop turns the motor off
- holding the box sensor still counts once
- Reset clears the count
- E-stop blocks Start until the fault is cleared
- Reset clears the fault after an emergency stop

## The PLC idea in one sentence

Inputs in, rules in the middle, outputs out, repeat forever.
