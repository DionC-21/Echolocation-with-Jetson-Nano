import pytest

from mapping.grid import FREE, OCCUPIED, UNKNOWN, OccupancyGrid, grid_from_scan
from mapping.scan import read_scan
from sim.fake_arduino import Room, serial_lines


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


def test_echo_marks_free_cells_up_to_an_occupied_cell():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.mark_echo(45, 0)
    assert grid.cells[10][10:16] == [FREE, FREE, FREE, FREE, OCCUPIED, UNKNOWN]
    assert grid.count(OCCUPIED) == 1
    assert grid.count(FREE) == 4


def test_diagonal_echo_leaves_no_gap_in_the_free_line():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.mark_echo(-62, 37)
    assert grid.state_at(-62, 37) == OCCUPIED
    for i in range(60):
        assert grid.state_at(-62 * i / 72, 37 * i / 72) == FREE


def test_a_later_pulse_does_not_erase_an_occupied_cell():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.mark_echo(45, 0)
    grid.mark_echo(85, 0)    # passes through the first echo's cell
    assert grid.state_at(45, 0) == OCCUPIED
    assert grid.state_at(85, 0) == OCCUPIED
    assert grid.state_at(65, 0) == FREE


def test_echo_beyond_the_map_marks_only_the_free_part():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.mark_echo(0, 300)
    assert grid.count(OCCUPIED) == 0
    assert grid.count(FREE) == 10


def test_echo_at_the_head_marks_only_its_own_cell():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.mark_echo(0, 0)
    assert grid.count(OCCUPIED) == 1
    assert grid.count(FREE) == 0


def test_to_text_draws_the_head_free_cells_and_the_echo():
    grid = OccupancyGrid(half_size_cm=30, cell_cm=10)
    grid.mark_echo(25, 0)
    grid.mark_echo(0, -25)
    assert grid.to_text().split("\n") == ["", "", "   H.#", "   .", "   .", "   #"]


def test_known_bounds_is_the_head_cell_on_an_empty_grid():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    assert grid.known_bounds() == (10, 10, 10, 10)


def test_known_bounds_covers_every_measured_cell():
    grid = OccupancyGrid(half_size_cm=100, cell_cm=10)
    grid.mark_echo(25, 0)
    grid.mark_echo(0, -25)
    assert grid.known_bounds() == (7, 10, 10, 12)


def test_cropped_text_drops_the_unknown_border():
    grid = OccupancyGrid(half_size_cm=450, cell_cm=10)
    grid.mark_echo(25, 0)
    grid.mark_echo(0, -25)
    assert grid.to_text(crop=True).split("\n") == ["H.#", ".", ".", "#"]


def test_cropped_text_of_an_empty_grid_is_just_the_head():
    assert OccupancyGrid().to_text(crop=True) == "H"

def test_grid_from_scan_maps_a_simulated_room():
    # Head in the middle of a 300 x 200 cm room: walls at x = +-150, y = +-100.
    grid = grid_from_scan(read_scan(serial_lines(Room(), 37)), half_size_cm=200)
    assert grid.state_at(155, 0) == OCCUPIED     # the wall straight ahead, at x = 150
    assert grid.state_at(-145, 0) == OCCUPIED    # the wall behind, at x = -150
    assert grid.state_at(100, 0) == FREE         # open floor on the way there
    assert grid.state_at(180, 0) == UNKNOWN      # behind the wall: never measured


def test_no_echo_readings_leave_the_grid_unknown():
    scan = read_scan(serial_lines(Room(1000, 1000, 500, 500), 37))
    assert scan.points == []
    grid = grid_from_scan(scan)
    assert grid.count(UNKNOWN) == grid.size * grid.size
