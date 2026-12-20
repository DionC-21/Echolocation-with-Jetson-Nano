import pytest

from mapping.reading import parse_line
from tools.run_sim import main


def test_default_run_prints_one_full_sweep(capsys):
    assert main([]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "READY"
    assert len(lines) == 1 + 37 * 3
    assert all(parse_line(line) is not None for line in lines[1:])
    assert lines[-1].startswith("2,180,")


def test_steps_option_sets_how_many_lines(capsys):
    main(["--steps", "2"])
    assert len(capsys.readouterr().out.splitlines()) == 1 + 2 * 3


def test_room_and_head_options_change_the_distances(capsys):
    main(["--steps", "1", "--width", "400", "--depth", "100", "--x", "50", "--y", "50"])
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "0,0,350"    # sensor 0 faces the far wall, 400 - 50 cm away


def test_head_outside_the_room_is_an_error(capsys):
    with pytest.raises(SystemExit) as stop:
        main(["--x", "500"])
    assert stop.value.code == 2
    assert "inside the room" in capsys.readouterr().err


def test_negative_steps_is_an_error():
    with pytest.raises(SystemExit):
        main(["--steps", "-1"])
