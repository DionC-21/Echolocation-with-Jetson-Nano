import pytest

from mapping.reading import Reading, parse_line


def test_parses_a_normal_line():
    assert parse_line("0,45,120") == Reading(sensor=0, angle=45, distance_cm=120)


def test_ignores_line_ending_and_spaces():
    assert parse_line(" 2, 180, 7\r\n") == Reading(2, 180, 7)


def test_zero_distance_means_no_echo():
    reading = parse_line("1,90,0")
    assert reading is not None
    assert not reading.has_echo
    assert parse_line("1,90,35").has_echo


@pytest.mark.parametrize(
    "line",
    [
        "READY",       # startup message from the sketch
        "",            # blank line
        "0,45",        # too few fields
        "0,45,120,9",  # too many fields
        "0,4x,120",    # not a number
        "0,45,12.5",   # the sketch only sends whole centimeters
        "3,45,120",    # there is no sensor 3
        "-1,45,120",
        "0,181,120",   # the servo stops at 180 degrees
        "0,-5,120",
        "0,45,-3",     # a distance cannot be negative
    ],
)
def test_rejects_lines_that_are_not_readings(line):
    assert parse_line(line) is None
