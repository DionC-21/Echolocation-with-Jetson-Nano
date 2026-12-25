import io

import pytest

from sim.fake_arduino import Room, serial_lines
from tools.show_map import main


def write_scan(path, room=Room(), steps=37):
    path.write_text("\n".join(serial_lines(room, steps)) + "\n")


def test_map_of_a_simulated_room_shows_walls_around_the_head(tmp_path, capsys):
    scan_file = tmp_path / "scan.txt"
    write_scan(scan_file)
    assert main([str(scan_file)]) == 0
    lines = capsys.readouterr().out.splitlines()
    picture, summary = lines[:-1], lines[-1]
    head_row = next(line for line in picture if "H" in line)
    assert head_row.startswith("#") and head_row.endswith("#")
    assert len(picture) < 30    # cropped: far fewer than the grid's 90 rows
    assert "from 111 echoes (0 readings with no echo, 1 lines skipped)" in summary


def test_full_option_prints_every_row_of_the_grid(tmp_path, capsys):
    scan_file = tmp_path / "scan.txt"
    write_scan(scan_file)
    main([str(scan_file), "--full", "--size", "200", "--cell", "20"])
    assert len(capsys.readouterr().out.split("\n")) == 20 + 2


def test_bigger_cells_give_a_smaller_picture(tmp_path, capsys):
    scan_file = tmp_path / "scan.txt"
    write_scan(scan_file)
    main([str(scan_file)])
    fine = capsys.readouterr().out.splitlines()
    main([str(scan_file), "--cell", "25"])
    coarse = capsys.readouterr().out.splitlines()
    assert len(coarse) < len(fine)
    assert "cells of 25 cm" in coarse[-1]


def test_map_reads_standard_input(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("0,0,25\n"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out.splitlines()[0] == "H.#"


@pytest.mark.parametrize("options", [["--cell", "0"], ["--size", "5"]])
def test_bad_grid_sizes_are_an_error(tmp_path, capsys, options):
    scan_file = tmp_path / "scan.txt"
    write_scan(scan_file)
    with pytest.raises(SystemExit) as stop:
        main([str(scan_file)] + options)
    assert stop.value.code == 2
    assert "--cell must be above 0" in capsys.readouterr().err


def test_input_without_readings_is_an_error(tmp_path, capsys):
    scan_file = tmp_path / "scan.txt"
    scan_file.write_text("READY\n")
    with pytest.raises(SystemExit):
        main([str(scan_file)])
    assert "no sonar readings" in capsys.readouterr().err
