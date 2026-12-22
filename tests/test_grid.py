import pytest

from mapping.grid import FREE, OCCUPIED, UNKNOWN, OccupancyGrid


def test_new_grid_is_all_unknown():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    assert grid.size == 20
    assert grid.count(UNKNOWN) == 400
    assert grid.count(FREE) == grid.count(OCCUPIED) == 0


def test_head_is_at_the_center_of_the_grid():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    assert grid.cell_at(0, 0) == (10, 10)
    assert grid.cell_at(-1, -1) == (9, 9)
    assert grid.cell_at(95, -100) == (0, 19)


def test_points_off_the_map_have_no_cell():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    assert grid.cell_at(100, 0) is None
    assert grid.cell_at(0, -100.5) is None
    assert grid.state_at(500, 500) == UNKNOWN


def test_grid_grows_to_cover_a_size_that_is_not_a_whole_number_of_cells():
    grid = OccupancyGrid(half_size_cm=95, cell_cm=10)
    assert grid.size == 20
    assert grid.cell_at(95, 0) is not None


def test_state_at_reads_the_cell_under_a_point():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.cells[10][12] = OCCUPIED
    assert grid.state_at(25, 3) == OCCUPIED
    assert grid.state_at(35, 3) == UNKNOWN


@pytest.mark.parametrize("half_size_cm, cell_cm", [(100, 0), (100, -5), (5, 10)])
def test_bad_sizes_are_rejected(half_size_cm, cell_cm):
    with pytest.raises(ValueError):
        OccupancyGrid(half_size_cm, cell_cm)
