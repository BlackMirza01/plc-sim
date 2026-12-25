import time

from logic import State, scan


def main():
    state = State()

    while True:
        command = input("s=start, p=stop, b=box, r=reset, q=quit: ").strip().lower()
        if command == "q":
            break
        scan(state, command, time.monotonic())
        print("Motor:", "ON" if state.motor else "OFF")
        print("Lamp:", "ON" if state.lamp else "OFF")
        print("Count:", state.count)


if __name__ == "__main__":
    main()
