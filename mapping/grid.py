"""An occupancy grid: a top-down map of the area around the sonar head.

The floor is cut into square cells. Each cell is UNKNOWN until a reading says
something about it, then FREE (sound passed through) or OCCUPIED (an echo
came from there). The sonar head sits at the center of the grid, at (0, 0).
"""

import math
from typing import Optional, Tuple

from mapping.scan import Scan

UNKNOWN = 0     # nothing measured here yet
FREE = 1        # a sound pulse crossed this cell without hitting anything
OCCUPIED = 2    # an echo came back from this cell


class OccupancyGrid:
    """A square grid of cells, `cell_cm` wide, reaching `half_size_cm` each way."""

    def __init__(self, half_size_cm: float = 450, cell_cm: float = 10):
        if cell_cm <= 0 or half_size_cm < cell_cm:
            raise ValueError("need cell_cm > 0 and half_size_cm >= cell_cm")
        self.cell_cm = cell_cm
        self.half_cells = math.ceil(half_size_cm / cell_cm)
        self.size = 2 * self.half_cells    # cells along each side
        self.cells = [[UNKNOWN] * self.size for _ in range(self.size)]

    def cell_at(self, x_cm: float, y_cm: float) -> Optional[Tuple[int, int]]:
        """Return the (row, col) of the cell holding this point, or None if off the map."""
        col = math.floor(x_cm / self.cell_cm) + self.half_cells
        row = math.floor(y_cm / self.cell_cm) + self.half_cells
        if 0 <= row < self.size and 0 <= col < self.size:
            return (row, col)
        return None

    def state_at(self, x_cm: float, y_cm: float) -> int:
        """State of the cell holding this point; off the map counts as UNKNOWN."""
        cell = self.cell_at(x_cm, y_cm)
        if cell is None:
            return UNKNOWN
        row, col = cell
        return self.cells[row][col]

    def count(self, state: int) -> int:
        """How many cells are in the given state."""
        return sum(row.count(state) for row in self.cells)

    def mark_echo(self, x_cm: float, y_cm: float) -> None:
        """Record an echo from (x, y): free cells up to it, occupied where it hit.

        The pulse left the head at (0, 0) and travelled in a straight line, so
        every cell it crossed on the way is free. A cell already marked
        occupied stays occupied, because another reading saw an object there.
        """
        end = self.cell_at(x_cm, y_cm)
        distance = math.hypot(x_cm, y_cm)
        step = self.cell_cm / 2    # half a cell, so no cell on the line is jumped over
        for i in range(int(distance / step) + 1):
            along = i * step / distance if distance else 0.0
            cell = self.cell_at(x_cm * along, y_cm * along)
            if cell is None or cell == end:
                continue
            row, col = cell
            if self.cells[row][col] != OCCUPIED:
                self.cells[row][col] = FREE
        if end is not None:
            self.cells[end[0]][end[1]] = OCCUPIED

    def known_bounds(self) -> Tuple[int, int, int, int]:
        """Smallest box of cells holding the head and every measured cell.

        Returned as (first_row, last_row, first_col, last_col), all inclusive.
        """
        rows = [self.half_cells]
        cols = [self.half_cells]
        for row, states in enumerate(self.cells):
            for col, state in enumerate(states):
                if state != UNKNOWN:
                    rows.append(row)
                    cols.append(col)
        return (min(rows), max(rows), min(cols), max(cols))

    def to_text(self, crop: bool = False) -> str:
        """Draw the grid as text: '#' occupied, '.' free, ' ' unknown, 'H' head.

        The top line is the largest y, so the picture matches a view from above.
        With crop=True the unknown border is cut off, so a big grid that was
        only measured near the middle still fits on a terminal screen.
        """
        symbols = {UNKNOWN: " ", FREE: ".", OCCUPIED: "#"}
        if crop:
            first_row, last_row, first_col, last_col = self.known_bounds()
        else:
            first_row, last_row, first_col, last_col = 0, self.size - 1, 0, self.size - 1
        lines = []
        for row in range(last_row, first_row - 1, -1):
            chars = [symbols[state] for state in self.cells[row]]
            if row == self.half_cells:
                chars[self.half_cells] = "H"
            lines.append("".join(chars[first_col:last_col + 1]).rstrip())
        return "\n".join(lines)

def grid_from_scan(scan: Scan, half_size_cm: float = 450,
                   cell_cm: float = 10) -> OccupancyGrid:
    """Build a grid from a Scan's echo points.

    Directions with no echo are left alone, so they stay UNKNOWN: the wall
    may be too far away, or at an angle that bounced the sound elsewhere.
    """
    grid = OccupancyGrid(half_size_cm, cell_cm)
    for x_cm, y_cm in scan.points:
        grid.mark_echo(x_cm, y_cm)
    return grid
