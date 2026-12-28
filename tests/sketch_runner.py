"""Compile an Arduino sketch against the mock core and run it on this computer."""

import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
MOCK = REPO / "tests" / "arduino_mock"


def run_sketch(name, build_dir, loops, echoes=()):
    """Run arduino/<name>/<name>.ino; return its serial lines and servo angles.

    `echoes` holds (echo pin, microseconds) pairs, replayed in order for each pin.
    """
    if shutil.which("g++") is None:
        pytest.skip("g++ is needed to compile the sketches")
    sketch = REPO / "arduino" / name / f"{name}.ino"
    program = build_dir / name
    subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", f"-I{MOCK}",
                    f'-DSKETCH="{sketch}"', str(MOCK / "run_sketch.cpp"),
                    "-o", str(program)], check=True)
    numbers = [str(number) for echo in echoes for number in echo]
    result = subprocess.run([str(program), str(loops)] + numbers,
                            capture_output=True, text=True, check=True)
    angles = [int(line.split()[1]) for line in result.stderr.splitlines()]
    return result.stdout.splitlines(), angles
