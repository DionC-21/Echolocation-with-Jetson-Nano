import math

import pytest

from drive.wheels import STOP, WheelSpeeds, mix_wheels


@pytest.mark.parametrize("forward, turn, left, right", [
    (0.5, 0, 0.5, 0.5),       # straight ahead
    (-0.5, 0, -0.5, -0.5),    # straight back
    (0, 0.5, -0.5, 0.5),      # counter-clockwise on the spot
    (0, -0.5, 0.5, -0.5),     # clockwise on the spot
    (0.5, 0.25, 0.25, 0.75),  # curve to the left
])
def test_mixes_forward_and_turn(forward, turn, left, right):
    assert mix_wheels(forward, turn) == WheelSpeeds(left, right)


def test_no_command_is_a_stop():
    assert mix_wheels(0, 0) == STOP


def test_too_much_speed_is_scaled_down_and_keeps_the_curve():
    wheels = mix_wheels(1, 0.5)    # would need left 0.5 and right 1.5
    assert wheels.right == 1
    assert wheels.left / wheels.right == pytest.approx(0.5 / 1.5)


@pytest.mark.parametrize("forward, turn", [(1.1, 0), (0, -2), (math.nan, 0), (0, math.nan)])
def test_values_out_of_range_are_rejected(forward, turn):
    with pytest.raises(ValueError):
        mix_wheels(forward, turn)
