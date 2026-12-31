"""The safety stop: check a driving command against the last scan before it runs.

This is the only way a command should reach the motors. It cancels driving
unless the path is known to be clear, so a missing echo or an old scan stops
the vehicle too.
"""

from drive.safety import Path, check_path
from drive.wheels import STOP, WheelSpeeds, mix_wheels
from mapping.scan import Scan

MAX_SCAN_AGE_S = 2.0    # a scan finished longer ago than this is not trusted


def guard_command(forward: float, turn: float, scan: Scan, scan_age_s: float,
                  stop_cm: float = 40, half_width_cm: float = 15) -> WheelSpeeds:
    """Return the wheel speeds that are safe to run now, or STOP.

    The command must be straight or a turn on the spot. A curve would leave
    the straight strip that check_path looks at, so it is rejected. Turning
    on the spot is allowed next to an obstacle, so the vehicle can turn away;
    it assumes the vehicle's corners do not swing out far.
    """
    wheels = mix_wheels(forward, turn)
    if forward and turn:
        raise ValueError("drive straight or turn on the spot, not both at once")
    if not 0 <= scan_age_s <= MAX_SCAN_AGE_S:
        return STOP
    if forward:
        heading_deg = 0 if forward > 0 else 180    # look behind when backing up
        if check_path(scan, stop_cm, half_width_cm, heading_deg) is not Path.CLEAR:
            return STOP
    return wheels
