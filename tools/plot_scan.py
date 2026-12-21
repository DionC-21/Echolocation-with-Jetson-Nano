"""Draw a radar view of a sonar scan and save it as a picture.

Run from the top folder of the repo, with a file of serial lines:

    python3 -m tools.run_sim > scan.txt
    python3 -m tools.plot_scan scan.txt --out radar.png

Use "-" as the file name to read the lines from standard input.
"""

import argparse
import math
import sys
from typing import List, Optional

from mapping.scan import Scan, read_scan
from sim.fake_arduino import MAX_RANGE_CM


def draw(scan: Scan, out_path: str) -> None:
    """Save a top-down picture of the scan to `out_path`."""
    import matplotlib
    matplotlib.use("Agg")    # draw straight to a file; no window needed
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 6))
    if scan.points:
        xs, ys = zip(*scan.points)
        ax.scatter(xs, ys, s=12, color="tab:blue", label="echo")
    for i, bearing in enumerate(scan.no_echo_bearings):
        theta = math.radians(bearing)
        ax.plot([0, MAX_RANGE_CM * math.cos(theta)],
                [0, MAX_RANGE_CM * math.sin(theta)],
                color="lightgray", linewidth=0.8, zorder=0,
                label="no echo (unknown)" if i == 0 else None)
    ax.plot(0, 0, marker="^", color="tab:red", linestyle="none", label="sonar head")
    ax.set_aspect("equal")
    ax.set_xlabel("x (cm)")
    ax.set_ylabel("y (cm)")
    ax.set_title(f"Sonar scan: {scan.readings} readings")
    ax.grid(True, linewidth=0.3)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, fontsize=8)
    fig.savefig(out_path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def main(argv: Optional[List[str]] = None) -> int:
    """Read the lines, draw the picture. Returns the exit code."""
    parser = argparse.ArgumentParser(
        description="Draw a radar view of sonar readings.")
    parser.add_argument("scan", help='file of serial lines, or "-" for standard input')
    parser.add_argument("--out", default="radar.png",
                        help="picture file to write (default: radar.png)")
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
    draw(scan, args.out)
    print(f"{len(scan.points)} echoes, {len(scan.no_echo_bearings)} with no echo, "
          f"{scan.skipped} lines skipped -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
