import io

import pytest

pytest.importorskip("matplotlib")    # the plot is optional; skip without it

from sim.fake_arduino import Room, serial_lines
from tools.plot_scan import main

PNG_START = b"\x89PNG"


def write_scan(path, room=Room(), steps=37):
    path.write_text("\n".join(serial_lines(room, steps)) + "\n")


def test_plot_writes_a_png_and_reports_the_counts(tmp_path, capsys):
    scan_file, out = tmp_path / "scan.txt", tmp_path / "radar.png"
    write_scan(scan_file)
    assert main([str(scan_file), "--out", str(out)]) == 0
    assert out.read_bytes()[:4] == PNG_START
    assert "111 echoes, 0 with no echo, 1 lines skipped" in capsys.readouterr().out


def test_plot_handles_a_scan_with_only_no_echo_readings(tmp_path, capsys):
    scan_file, out = tmp_path / "scan.txt", tmp_path / "radar.png"
    write_scan(scan_file, Room(1000, 1000, 500, 500), steps=1)
    assert main([str(scan_file), "--out", str(out)]) == 0
    assert "0 echoes, 3 with no echo" in capsys.readouterr().out


def test_plot_reads_standard_input(tmp_path, monkeypatch):
    out = tmp_path / "radar.png"
    monkeypatch.setattr("sys.stdin", io.StringIO("0,0,100\n1,0,80\n"))
    assert main(["-", "--out", str(out)]) == 0
    assert out.exists()


def test_input_without_readings_is_an_error(tmp_path, capsys):
    scan_file = tmp_path / "scan.txt"
    scan_file.write_text("READY\n")
    with pytest.raises(SystemExit) as stop:
        main([str(scan_file)])
    assert stop.value.code == 2
    assert "no sonar readings" in capsys.readouterr().err


def test_missing_file_is_an_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main([str(tmp_path / "nope.txt")])
    assert "cannot read" in capsys.readouterr().err
