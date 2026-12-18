import pytest

from mapping.geometry import bearing_deg, to_point
from mapping.reading import Reading


def test_sensor_zero_bearing_is_the_servo_angle():
    assert bearing_deg(0, 45) == 45


def test_other_sensors_are_offset_by_120_degrees():
    assert bearing_deg(1, 45) == 165
    assert bearing_deg(2, 45) == 285


def test_bearing_wraps_past_360():
    assert bearing_deg(2, 180) == 60


def test_one_sweep_covers_the_full_circle():
    seen = {bearing_deg(s, a) for s in range(3) for a in range(0, 181)}
    assert seen == set(range(360))


def test_point_straight_ahead():
    assert to_point(Reading(0, 0, 100)) == pytest.approx((100, 0))


def test_point_to_the_left():
    assert to_point(Reading(0, 90, 50)) == pytest.approx((0, 50))


def test_point_uses_the_sensor_offset():
    # Sensor 1 with the servo at 60 degrees faces 180 degrees: straight back.
    assert to_point(Reading(1, 60, 80)) == pytest.approx((-80, 0))


def test_no_echo_gives_no_point():
    assert to_point(Reading(0, 90, 0)) is None
