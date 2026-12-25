"""Print an occupancy-grid map of a sonar scan in the terminal.

Run from the top folder of the repo, with a file of serial lines:

    python3 -m tools.run_sim > scan.txt
    python3 -m tools.show_map scan.txt

Use "-" as the file name to read the lines from standard input.
"""

import argparse
import sys
from typing import List, Optional

from mapping.grid import FREE, OCCUPIED, grid_from_scan
from mapping.scan import read_scan


def main(argv: Optional[List[str]] = None) -> int:
    """Read the lines, build the grid, print it. Returns the exit code."""
    parser = argparse.ArgumentParser(
        description="Print a text map of sonar readings: "
                    "'#' occupied, '.' free, blank unknown, 'H' sonar head.")
    parser.add_argument("scan", help='file of serial lines, or "-" for standard input')
    parser.add_argument("--cell", type=float, default=10.0,
                        help="width of one map cell in cm (default: 10)")
    parser.add_argument("--size", type=float, default=450.0,
                        help="how far the map reaches from the head in cm (default: 450)")
    parser.add_argument("--full", action="store_true",
                        help="print the whole grid instead of only the measured part")
    args = parser.parse_args(argv)
    if args.scan == "-":
        scan = read_scan(sys.stdin)
    else:
        try:
            with open(args.scan) as scan_file:
                scan = read_scan(scan_file)
        except OSError as error:
            parser.error(f"cannot read {args.scan}: {error.strerror}")
    if scan.readings == 0:
        parser.error("no sonar readings found in the input")
    try:
        grid = grid_from_scan(scan, half_size_cm=args.size, cell_cm=args.cell)
    except ValueError:
        parser.error("--cell must be above 0 and --size at least one cell")
    print(grid.to_text(crop=not args.full))
    print(f"{grid.count(OCCUPIED)} occupied and {grid.count(FREE)} free cells "
          f"of {args.cell:g} cm, from {len(scan.points)} echoes "
          f"({len(scan.no_echo_bearings)} readings with no echo, "
          f"{scan.skipped} lines skipped)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
