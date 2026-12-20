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

from sim.fake_arduino import Room, serial_lines

ONE_SWEEP_STEPS = 37    # servo steps from 0 to 180 degrees, 5 degrees apart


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
        room = Room(args.width, args.depth, head_x, head_y)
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
