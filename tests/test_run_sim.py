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


def test_box_option_puts_an_obstacle_in_the_room(capsys):
    main(["--steps", "1", "--box", "200,90,20,20"])
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "0,0,50"    # the box's near side is 200 - 150 cm from the head


def test_box_option_can_be_repeated(capsys):
    main(["--steps", "37", "--box", "200,90,20,20", "--box", "140,150,20,20"])
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "0,0,50"
    assert "0,90,50" in lines    # the second box is 150 - 100 cm above the head


@pytest.mark.parametrize("text", ["200,90,20", "200,90,wide,20", "200,90,0,20"])
def test_bad_box_is_an_error(text, capsys):
    with pytest.raises(SystemExit) as stop:
        main(["--box", text])
    assert stop.value.code == 2
    assert "box" in capsys.readouterr().err


def test_box_around_the_head_is_an_error(capsys):
    with pytest.raises(SystemExit):
        main(["--box", "140,90,20,20"])
    assert "inside a box" in capsys.readouterr().err
