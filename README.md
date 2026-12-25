# Mini PLC simulator

A Python scan loop with a motor latch, a 3-second lamp timer and a box counter.

## Run

    python main.py

Commands: `s` start, `p` stop, `b` box, `r` reset, `q` quit, Enter for the next scan.

## Test

    python -m pip install pytest
    python -m pytest -v
