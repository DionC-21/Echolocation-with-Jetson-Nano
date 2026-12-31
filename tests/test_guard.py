import math

import pytest

from drive.guard import MAX_SCAN_AGE_S, guard_command
from drive.wheels import STOP, WheelSpeeds
from mapping.scan import Scan

OPEN = Scan(points=[(200.0, 0.0), (-200.0, 0.0)])
WALL_AHEAD = Scan(points=[(30.0, 0.0), (-200.0, 0.0)])
WALL_BEHIND = Scan(points=[(200.0, 0.0), (-30.0, 0.0)])


def test_clear_path_lets_the_command_through():
    assert guard_command(0.5, 0, OPEN, 0) == WheelSpeeds(0.5, 0.5)
    assert guard_command(-0.5, 0, OPEN, 0) == WheelSpeeds(-0.5, -0.5)


def test_obstacle_stops_only_driving_toward_it():
    assert guard_command(0.5, 0, WALL_AHEAD, 0) == STOP
    assert guard_command(-0.5, 0, WALL_AHEAD, 0) != STOP
    assert guard_command(-0.5, 0, WALL_BEHIND, 0) == STOP
    assert guard_command(0.5, 0, WALL_BEHIND, 0) != STOP


def test_can_turn_away_from_an_obstacle():
    assert guard_command(0, 0.5, WALL_AHEAD, 0) == WheelSpeeds(-0.5, 0.5)


def test_unknown_path_stops():
    assert guard_command(0.5, 0, Scan(), 0) == STOP
    assert guard_command(0.5, 0, Scan(no_echo_bearings=[0]), 0) == STOP


@pytest.mark.parametrize("age_s", [MAX_SCAN_AGE_S + 0.1, -1, math.nan])
def test_untrusted_scan_age_stops_driving_and_turning(age_s):
    assert guard_command(0.5, 0, OPEN, age_s) == STOP
    assert guard_command(0, 0.5, OPEN, age_s) == STOP


def test_curve_is_rejected():
    with pytest.raises(ValueError):
        guard_command(0.5, 0.2, OPEN, 0)
