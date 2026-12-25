import asyncio
import time
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from conveyor import Conveyor
from logic import State, scan
from thermal import MotorTemperature

COMMANDS = {"start": "s", "stop": "p", "box": "b", "reset": "r", "estop": "e", "clear": "c"}
PAGE = Path(__file__).parent / "index.html"

state = State()
belt = Conveyor()
temperature = MotorTemperature()
pending = deque()  # button presses waiting for the next scan


async def scan_loop():
    """Run the PLC logic every 100 ms, like a real scan cycle."""
    last = time.monotonic()
    while True:
        now = time.monotonic()
        elapsed = now - last
        belt.update(state.motor, elapsed)
        temperature.update(state.motor, elapsed)
        last = now
        command = pending.popleft() if pending else ""
        scan(state, command, now, sensor=belt.sensor, overheat=temperature.hot)
        await asyncio.sleep(0.1)


@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(scan_loop())
    yield
    task.cancel()


app = FastAPI(lifespan=lifespan)


@app.get("/")
def page():
    return FileResponse(PAGE)


@app.get("/state")
async def read_state():
    return {
        "motor": state.motor,
        "lamp": state.lamp,
        "running": state.running,
        "count": state.count,
        "batch": state.box_counter.pv,
        "fault": state.fault,
        "trip": state.trip,
        "packing": state.packing,
        "position": belt.position,
        "sensor": belt.sensor,
        "temperature": temperature.value,
        "limit": temperature.limit,
        "hot": temperature.hot,
    }


@app.post("/command/{name}")
async def send_command(name: str):
    if name not in COMMANDS:
        raise HTTPException(status_code=404, detail="Unknown command")
    pending.append(COMMANDS[name])
    return {"accepted": name}


@app.post("/batch/{count}")
async def set_batch(count: int):
    if count < 1 or count > 20:
        raise HTTPException(status_code=400, detail="Batch must be from 1 to 20")
    state.box_counter.pv = count
    return {"batch": count}
