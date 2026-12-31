"""Turn a driving command into speeds for the left and right wheels.

The vehicle steers like a tank: it turns by running one side faster than the
other. All values go from -1 (full speed back) to 1 (full speed ahead).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class WheelSpeeds:
    """How fast each side should run, as a share of full speed."""

    left: float
    right: float


STOP = WheelSpeeds(0.0, 0.0)


def mix_wheels(forward: float, turn: float) -> WheelSpeeds:
    """Combine a forward speed and a turning speed into wheel speeds.

    A positive `turn` is counter-clockwise seen from above, the same way
    bearings grow, so the right side runs faster.
    """
    for name, value in (("forward", forward), ("turn", turn)):
        if not -1 <= value <= 1:    # also catches NaN, which fails every comparison
            raise ValueError(f"{name} must be from -1 to 1, not {value}")
    left, right = forward - turn, forward + turn
    # Past full speed, slow both sides by the same factor so the curve keeps its shape.
    scale = max(1.0, abs(left), abs(right))
    return WheelSpeeds(left / scale, right / scale)
