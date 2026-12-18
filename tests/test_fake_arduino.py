import pytest

from sim.fake_arduino import MAX_RANGE_CM, Room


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

