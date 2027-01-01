import math

import pytest

from drive.guard import guard_command
from drive.motor_line import SEND_EVERY_S, motor_line
from drive.wheels import STOP, WheelSpeeds
from mapping.scan import Scan
from tests.sketch_runner import motor_holds, run_events

OPEN = Scan(points=[(200.0, 0.0)])
WALL_AHEAD = Scan(points=[(30.0, 0.0)])


@pytest.mark.parametrize("wheels, line", [
    (STOP, "M,0,0\n"),
    (WheelSpeeds(1, -1), "M,100,-100\n"),
    (WheelSpeeds(0.333, -0.666), "M,33,-67\n"),
    (WheelSpeeds(-0.001, 0), "M,0,0\n"),    # never "-0"
])
def test_writes_whole_percents(wheels, line):
    assert motor_line(wheels) == line


@pytest.mark.parametrize("wheels", [WheelSpeeds(1.01, 0), WheelSpeeds(0, math.nan)])
def test_impossible_speeds_are_rejected(wheels):
    with pytest.raises(ValueError):
        motor_line(wheels)


def test_guarded_commands_reach_the_motors_of_the_real_sketch(tmp_path):
    send_ms = int(SEND_EVERY_S * 1000)
    steps = [(0.5, 0, OPEN), (0.5, 0, WALL_AHEAD), (0, 0.5, WALL_AHEAD)]
    commands = [(i * send_ms, motor_line(guard_command(forward, turn, scan, 0)).strip())
                for i, (forward, turn, scan) in enumerate(steps)]
    lines, events = run_events("motor_driver", tmp_path, 3 * send_ms, commands=commands)
    motors = [(left, right) for left, right, _ in motor_holds(events)]
    assert motors == ([(127, 127)] * send_ms       # clear path: both sides forward
                      + [(0, 0)] * send_ms         # wall ahead: the guard stops it
                      + [(-127, 127)] * send_ms)   # turning left on the spot is allowed
    assert lines == ["READY"]                      # no TIMEOUT at this sending rate
