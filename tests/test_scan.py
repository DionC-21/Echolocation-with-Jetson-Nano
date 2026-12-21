import pytest

from mapping.scan import read_scan
from sim.fake_arduino import Room, serial_lines


def test_echoes_become_points():
    scan = read_scan(["0,0,100", "0,90,50"])
    assert scan.points == [pytest.approx((100, 0)), pytest.approx((0, 50))]
    assert scan.no_echo_bearings == []


def test_no_echo_is_kept_as_a_bearing_not_a_point():
    scan = read_scan(["1,45,0"])
    assert scan.points == []
    assert scan.no_echo_bearings == [165]


def test_lines_that_are_not_readings_are_counted_and_skipped():
    scan = read_scan(["READY", "", "0,10,", "0,10,30\n"])
    assert scan.skipped == 3
    assert scan.readings == 1


def test_empty_input_gives_an_empty_scan():
    scan = read_scan([])
    assert (scan.readings, scan.skipped) == (0, 0)


def test_simulated_sweep_puts_every_point_on_a_wall():
    # Head in the middle of a 300 x 200 cm room: walls at x = +-150, y = +-100.
    scan = read_scan(serial_lines(Room(), 37))
    assert scan.skipped == 1    # the READY line
    assert scan.readings == 37 * 3
    for x, y in scan.points:
        on_side_wall = abs(abs(x) - 150) <= 1.5
        on_end_wall = abs(abs(y) - 100) <= 1.5
        assert on_side_wall or on_end_wall


def test_far_walls_show_up_as_no_echo():
    scan = read_scan(serial_lines(Room(1000, 1000, 500, 500), 1))
    assert scan.points == []
    assert scan.no_echo_bearings == [0, 120, 240]
