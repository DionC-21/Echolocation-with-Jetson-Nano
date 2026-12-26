"""Print the serial lines a simulated sonar head would send.

Run from the top folder of the repo:

    python3 -m tools.run_sim --steps 37

The output has the same format as the real Arduino sketch, so it can be read
on screen or saved to a file and fed to the mapping code.
"""

import argparse
import os
import sys
import time
from typing import List, Optional

from sim.fake_arduino import Box, Room, serial_lines

ONE_SWEEP_STEPS = 37    # servo steps from 0 to 180 degrees, 5 degrees apart


def parse_box(text: str) -> Box:
    """Turn "x,y,width,depth" (all in cm) into a Box for the --box option."""
    parts = text.split(",")
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("a box needs four numbers: x,y,width,depth")
    try:
        x_cm, y_cm, width_cm, depth_cm = (float(part) for part in parts)
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a number in box {text!r}")
    if width_cm <= 0 or depth_cm <= 0:
        raise argparse.ArgumentTypeError("box width and depth must be above 0")
    return Box(x_cm, y_cm, width_cm, depth_cm)


def build_parser() -> argparse.ArgumentParser:
    """Describe the command-line options."""
    parser = argparse.ArgumentParser(
        description="Print fake sonar readings from a simulated room.")
    parser.add_argument("--steps", type=int, default=ONE_SWEEP_STEPS,
                        help="servo steps to simulate (default: one sweep, 37)")
    parser.add_argument("--width", type=float, default=300.0,
                        help="room width in cm (default: 300)")
    parser.add_argument("--depth", type=float, default=200.0,
                        help="room depth in cm (default: 200)")
    parser.add_argument("--x", type=float, default=None,
                        help="sonar head x position in cm (default: middle)")
    parser.add_argument("--y", type=float, default=None,
                        help="sonar head y position in cm (default: middle)")
    parser.add_argument("--box", type=parse_box, action="append", default=[],
                        metavar="X,Y,WIDTH,DEPTH",
                        help="add a box obstacle, in cm from the room's corner "
                             "(can be given more than once)")
    parser.add_argument("--delay", type=float, default=0.0,
                        help="seconds to wait between lines (default: 0)")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Run the simulator and print its lines. Returns the exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.steps < 0:
        parser.error("--steps cannot be negative")
    if args.delay < 0:
        parser.error("--delay cannot be negative")
    head_x = args.width / 2 if args.x is None else args.x
    head_y = args.depth / 2 if args.y is None else args.y
    try:
        room = Room(args.width, args.depth, head_x, head_y, tuple(args.box))
    except ValueError as error:
        parser.error(str(error))
    try:
        for line in serial_lines(room, args.steps):
            print(line, flush=True)
            if args.delay:
                time.sleep(args.delay)
    except BrokenPipeError:
        # The reader (for example `head`) closed early. Point stdout at
        # nothing so Python does not complain again when it exits.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    return 0


if __name__ == "__main__":
    sys.exit(main())
