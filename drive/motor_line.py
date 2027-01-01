"""Write wheel speeds as the text command that motor_driver.ino understands.

Example: WheelSpeeds(0.5, -0.5) becomes "M,50,-50" and a line end.
"""

from drive.wheels import WheelSpeeds

# The sketch stops the motors after 500 ms without a command. Sending this
# often means one lost line does not make the vehicle stutter.
SEND_EVERY_S = 0.2


def motor_line(wheels: WheelSpeeds) -> str:
    """Return the serial line for these speeds, as whole percents."""
    for side, speed in (("left", wheels.left), ("right", wheels.right)):
        if not -1 <= speed <= 1:    # also catches NaN, which fails every comparison
            raise ValueError(f"{side} speed must be from -1 to 1, not {speed}")
    return f"M,{round(wheels.left * 100)},{round(wheels.right * 100)}\n"
