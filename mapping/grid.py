"""An occupancy grid: a top-down map of the area around the sonar head.

The floor is cut into square cells. Each cell is UNKNOWN until a reading says
something about it, then FREE (sound passed through) or OCCUPIED (an echo
came from there). The sonar head sits at the center of the grid, at (0, 0).
"""

import math
from typing import Optional, Tuple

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
