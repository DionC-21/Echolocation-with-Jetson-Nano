"""A pretend two-wheel vehicle that carries the sonar head around a Room.

It stands still for each scan, then moves for a short time, then scans again.
Wheels never slip here, which real ones do. Hitting something is an error,
judged at the sonar head only: the vehicle's body has no size.
"""

import math
from dataclasses import replace

from drive.wheels import WheelSpeeds
from mapping.scan import Scan, read_scan
from sim.fake_arduino import Room, serial_lines

ONE_SWEEP_STEPS = 37


class SimVehicle:
    """Tracks where the vehicle is in the room and which way it faces."""

    def __init__(self, room: Room, heading_deg: float = 0,
                 top_speed_cm_s: float = 30, wheel_gap_cm: float = 15):
        self.room = room                  # also holds the head's position
        self.heading_deg = heading_deg    # 0 faces along +x, grows counter-clockwise
        self.top_speed_cm_s = top_speed_cm_s
        self.wheel_gap_cm = wheel_gap_cm

    def scan(self) -> Scan:
        """One full sweep from the current spot, relative to the vehicle."""
        return read_scan(serial_lines(self.room, ONE_SWEEP_STEPS, self.heading_deg))

    def move(self, wheels: WheelSpeeds, seconds: float) -> None:
        """Run the wheels for a while. Raises ValueError on hitting a wall or box."""
        left_cm = wheels.left * self.top_speed_cm_s * seconds
        right_cm = wheels.right * self.top_speed_cm_s * seconds
        turned = (right_cm - left_cm) / self.wheel_gap_cm    # in radians
        # Exact when driving straight or turning on the spot; close for short curves.
        theta = math.radians(self.heading_deg) + turned / 2
        forward_cm = (left_cm + right_cm) / 2
        # Room refuses a head inside a box or outside the walls, so this can raise.
        self.room = replace(self.room,
                            head_x_cm=self.room.head_x_cm + forward_cm * math.cos(theta),
                            head_y_cm=self.room.head_y_cm + forward_cm * math.sin(theta))
        self.heading_deg = (self.heading_deg + math.degrees(turned)) % 360
