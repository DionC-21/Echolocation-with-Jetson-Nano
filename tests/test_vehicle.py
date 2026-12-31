import pytest

from drive.guard import guard_command
from drive.wheels import WheelSpeeds, mix_wheels
from sim.fake_arduino import Box, Room
from sim.vehicle import SimVehicle

BOX_AHEAD = Room(400, 200, 60, 100, boxes=(Box(250, 80, 40, 40),))
QUARTER_SECOND = 0.25


def drive(vehicle, forward, turn, steps):
    """Scan, check the command, move; repeated `steps` times."""
    for _ in range(steps):
        vehicle.move(guard_command(forward, turn, vehicle.scan(), 0), QUARTER_SECOND)


def test_straight_move_follows_the_heading():
    vehicle = SimVehicle(Room(), heading_deg=90)
    vehicle.move(WheelSpeeds(0.5, 0.5), 2)    # half of 30 cm/s for 2 s
    assert vehicle.room.head_x_cm == pytest.approx(150)
    assert vehicle.room.head_y_cm == pytest.approx(130)


def test_turn_on_the_spot_changes_only_the_heading():
    vehicle = SimVehicle(Room())
    vehicle.move(WheelSpeeds(-0.5, 0.5), 0.5)    # each wheel 7.5 cm: 1 radian
    assert vehicle.heading_deg == pytest.approx(57.3, abs=0.1)
    assert (vehicle.room.head_x_cm, vehicle.room.head_y_cm) == (150, 100)


def test_scan_is_relative_to_the_vehicle():
    ahead = SimVehicle(Room(), heading_deg=90).scan().points[0]
    assert ahead == pytest.approx((100, 0))    # the y = 200 wall, straight ahead


def test_without_the_guard_the_vehicle_hits_the_box():
    vehicle = SimVehicle(BOX_AHEAD)
    with pytest.raises(ValueError, match="inside a box"):
        for _ in range(60):
            vehicle.move(mix_wheels(0.5, 0), QUARTER_SECOND)


def test_guard_stops_short_of_the_box_then_allows_turning_away():
    vehicle = SimVehicle(BOX_AHEAD)
    drive(vehicle, 0.5, 0, 60)
    gap_cm = 250 - vehicle.room.head_x_cm
    assert 30 < gap_cm <= 40    # stop distance is 40 cm, one move is 3.75 cm

    drive(vehicle, 0, 0.5, 3)    # turn left about 86 degrees
    y_before = vehicle.room.head_y_cm
    drive(vehicle, 0.5, 0, 2)
    assert vehicle.room.head_y_cm > y_before
