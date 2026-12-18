from itertools import islice

import pytest

from mapping.geometry import to_point
from mapping.reading import parse_line
from sim.fake_arduino import MAX_RANGE_CM, Room, serial_lines, sweep_angles


def test_distance_to_each_wall():
    room = Room(width_cm=300, depth_cm=200, head_x_cm=100, head_y_cm=50)
    assert room.distance_cm(0) == 200      # +x wall
    assert room.distance_cm(90) == 150     # +y wall
    assert room.distance_cm(180) == 100    # x = 0 wall
    assert room.distance_cm(270) == 50     # y = 0 wall


def test_wall_out_of_range_reads_zero():
    room = Room(width_cm=2000, depth_cm=200, head_x_cm=100, head_y_cm=100)
    assert 2000 - 100 > MAX_RANGE_CM
    assert room.distance_cm(0) == 0


def test_head_must_be_inside_the_room():
    with pytest.raises(ValueError):
        Room(width_cm=300, depth_cm=200, head_x_cm=300, head_y_cm=100)


def test_sweep_goes_up_then_back():
    angles = list(islice(sweep_angles(), 74))
    assert angles[:3] == [0, 5, 10]
    assert angles[36] == 180
    assert angles[37] == 175
    assert angles[72:] == [0, 5]


def test_lines_start_with_ready_then_three_per_step():
    lines = list(serial_lines(Room(), steps=2))
    assert lines[0] == "READY"
    assert [line.split(",")[:2] for line in lines[1:]] == [
        ["0", "0"], ["1", "0"], ["2", "0"],
        ["0", "5"], ["1", "5"], ["2", "5"],
    ]


def test_parsed_points_land_on_the_walls():
    room = Room(width_cm=300, depth_cm=200, head_x_cm=120, head_y_cm=80)
    readings = [parse_line(line) for line in serial_lines(room, steps=37)]
    assert readings[0] is None             # "READY" is not a reading
    assert len(readings) == 1 + 37 * 3
    for reading in readings[1:]:
        x, y = to_point(reading)
        x, y = x + room.head_x_cm, y + room.head_y_cm
        gap = min(x, room.width_cm - x, y, room.depth_cm - y)
        # Distances are cut down to whole cm, so a point may fall just short.
        assert -1e-6 <= gap < 1.0
