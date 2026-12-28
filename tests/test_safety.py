import pytest

from drive.safety import Path, check_path
from mapping.scan import Scan, read_scan
from sim.fake_arduino import Box, Room, serial_lines


def check_room(room, heading_deg=0):
    scan = read_scan(serial_lines(room, 37))
    return check_path(scan, stop_cm=40, half_width_cm=15, heading_deg=heading_deg)


def test_open_floor_with_a_far_wall_is_clear():
    assert check_room(Room()) is Path.CLEAR


def test_box_inside_the_stop_distance_blocks_only_that_heading():
    room = Room(boxes=(Box(180, 90, 20, 20),))    # near side is 30 cm ahead
    assert check_room(room) is Path.BLOCKED
    assert check_room(room, heading_deg=180) is Path.CLEAR


def test_box_beside_the_strip_does_not_block():
    assert check_room(Room(boxes=(Box(150, 120, 20, 20),))) is Path.CLEAR
    assert check_room(Room(boxes=(Box(150, 110, 20, 20),))) is Path.BLOCKED


def test_no_echo_ahead_is_unknown_not_clear():
    assert check_room(Room(1000, 1000, 500, 500)) is Path.UNKNOWN
    one_silent = Scan(points=[(200.0, 0.0)], no_echo_bearings=[355])
    assert check_path(one_silent, 40, 15) is Path.UNKNOWN


def test_never_looking_ahead_is_unknown():
    assert check_path(Scan(points=[(-100.0, 0.0)]), 40, 15) is Path.UNKNOWN


def test_heading_wraps_around_at_360():
    scan = Scan(points=[(30.0, -1.0)])    # bearing just under 360
    assert check_path(scan, 40, 15, heading_deg=0) is Path.BLOCKED
    assert check_path(scan, 40, 15, heading_deg=360) is Path.BLOCKED


@pytest.mark.parametrize("stop_cm, half_width_cm", [(0, 15), (40, -1)])
def test_bad_sizes_are_rejected(stop_cm, half_width_cm):
    with pytest.raises(ValueError):
        check_path(Scan(), stop_cm, half_width_cm)
