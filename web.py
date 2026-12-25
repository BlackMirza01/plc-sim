import asyncio
import time
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from conveyor import Conveyor
from logic import State, scan

COMMANDS = {"start": "s", "stop": "p", "box": "b", "reset": "r", "estop": "e", "clear": "c"}
PAGE = Path(__file__).parent / "index.html"

state = State()
belt = Conveyor()
pending = deque()  # button presses waiting for the next scan


async def scan_loop():
    """Run the PLC logic every 100 ms, like a real scan cycle."""
    last = time.monotonic()
    while True:
        now = time.monotonic()
        belt.update(state.motor, now - last)
        last = now
        command = pending.popleft() if pending else ""
        scan(state, command, now, sensor=belt.sensor)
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
    return {"motor": state.motor, "lamp": state.lamp, "count": state.count, "fault": state.fault, "packing": state.packing,
            "position": belt.position, "sensor": belt.sensor}


@app.post("/command/{name}")
async def send_command(name: str):
    if name not in COMMANDS:
        raise HTTPException(status_code=404, detail="Unknown command")
    pending.append(COMMANDS[name])
    return {"accepted": name}
