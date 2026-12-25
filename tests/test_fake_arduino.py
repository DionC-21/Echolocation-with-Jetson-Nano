from itertools import islice

import pytest

from mapping.geometry import to_point
from mapping.reading import parse_line
from sim.fake_arduino import MAX_RANGE_CM, Box, Room, serial_lines, sweep_angles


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


def test_box_in_front_of_a_wall_is_what_the_sensor_sees():
    box = Box(x_cm=200, y_cm=80, width_cm=40, depth_cm=40)
    room = Room(width_cm=300, depth_cm=200, head_x_cm=100, head_y_cm=100, boxes=(box,))
    assert room.distance_cm(0) == 100      # the near side of the box, at x = 200
    assert room.distance_cm(180) == 100    # nothing that way but the x = 0 wall
    assert room.distance_cm(90) == 100     # the ray runs alongside the box, not into it


def test_ray_that_passes_beside_a_box_reaches_the_wall():
    box = Box(x_cm=200, y_cm=80, width_cm=40, depth_cm=40)
    room = Room(width_cm=300, depth_cm=200, head_x_cm=100, head_y_cm=100, boxes=(box,))
    assert room.distance_cm(45) == 141     # hits the y = 200 wall above the box
    assert room.distance_cm(10) == 101     # still clips the box's near side


def test_nearest_of_two_boxes_wins():
    near = Box(x_cm=150, y_cm=90, width_cm=10, depth_cm=20)
    far = Box(x_cm=220, y_cm=50, width_cm=30, depth_cm=100)
    room = Room(head_x_cm=100, head_y_cm=100, boxes=(far, near))
    assert room.distance_cm(0) == 50


def test_box_behind_the_head_is_not_hit():
    box = Box(x_cm=20, y_cm=90, width_cm=30, depth_cm=20)
    assert box.ray_hit_cm(100, 100, 1.0, 0.0) is None
    assert box.ray_hit_cm(100, 100, -1.0, 0.0) == 50


def test_head_cannot_stand_inside_a_box():
    with pytest.raises(ValueError):
        Room(boxes=(Box(x_cm=140, y_cm=90, width_cm=20, depth_cm=20),))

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
