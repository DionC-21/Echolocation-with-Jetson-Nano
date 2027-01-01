"""Compile an Arduino sketch against the mock core and run it on this computer."""

import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
MOCK = REPO / "tests" / "arduino_mock"


def run_events(name, build_dir, loops, echoes=(), commands=()):
    """Run arduino/<name>/<name>.ino; return its serial lines and the mock's log.

    `name` can also be the full path of another sketch, without its .ino.
    `echoes` holds (echo pin, microseconds) pairs, replayed in order for each pin.
    `commands` holds (ms, text) pairs: serial lines sent to the sketch at that time.
    """
    if shutil.which("g++") is None:
        pytest.skip("g++ is needed to compile the sketches")
    sketch = REPO / "arduino" / name / f"{name}.ino"
    program = build_dir / name
    subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", f"-I{MOCK}",
                    f'-DSKETCH="{sketch}"', str(MOCK / "run_sketch.cpp"),
                    "-o", str(program)], check=True)
    numbers = [str(number) for echo in echoes for number in echo]
    sent = "".join(f"{ms} {text}\n" for ms, text in commands)
    result = subprocess.run([str(program), str(loops)] + numbers, input=sent,
                            capture_output=True, text=True, check=True)
    events = [line.split() for line in result.stderr.splitlines()]
    return result.stdout.splitlines(), events


def run_sketch(name, build_dir, loops, echoes=()):
    """Run a sketch; return its serial lines and the servo angles it set."""
    lines, events = run_events(name, build_dir, loops, echoes)
    return lines, [int(event[1]) for event in events if event[0] == "servo"]


def motor_holds(events):
    """List (left, right, ms): what the motors did during each wait.

    Speeds are the PWM value, 0 to 255, and negative when running backward.
    """
    pins, holds = {}, []
    for kind, *numbers in events:
        if kind in ("pin", "pwm"):
            pins[int(numbers[0])] = int(numbers[1])
        elif kind == "wait":
            left = pins[5] * (pins[14] - pins[15])     # ENA, IN1 (A0), IN2 (A1)
            right = pins[6] * (pins[16] - pins[17])    # ENB, IN3 (A2), IN4 (A3)
            holds.append((left, right, int(numbers[0])))
    return holds
