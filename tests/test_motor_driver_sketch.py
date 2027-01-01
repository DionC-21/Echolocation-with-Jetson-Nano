from tests.sketch_runner import motor_holds, run_events


def speeds(tmp_path, loops, commands):
    """Motor speeds (left, right) at each millisecond, and the serial lines."""
    lines, events = run_events("motor_driver", tmp_path, loops, commands=commands)
    return [(left, right) for left, right, _ in motor_holds(events)], lines


def test_motors_are_off_until_a_command_arrives(tmp_path):
    motors, lines = speeds(tmp_path, 20, [(10, "M,100,-50")])
    assert motors == [(0, 0)] * 10 + [(255, -127)] * 10
    assert lines == ["READY"]


def test_stops_when_commands_stop_arriving(tmp_path):
    motors, lines = speeds(tmp_path, 1200, [(0, "M,50,50"), (400, "M,50,50")])
    assert motors == [(127, 127)] * 900 + [(0, 0)] * 300    # 500 ms after the last one
    assert lines == ["READY", "TIMEOUT"]


def test_bad_lines_change_nothing_and_do_not_delay_the_stop(tmp_path):
    bad = ["", "M", "M,", "M,50", "M,50,", "M,,50", "M,50,50,50", "M,50,5x", "X,50,50",
           "M,101,0", "M,0,-101", "M,65586,0", "M,50M,50,50", "M,50,50" + " " * 300]
    commands = [(0, "M,20,20")] + [(100 + i, text) for i, text in enumerate(bad)]
    motors, _ = speeds(tmp_path, 600, commands)
    assert motors == [(51, 51)] * 500 + [(0, 0)] * 100


def test_a_good_line_works_right_after_one_that_was_too_long(tmp_path):
    motors, _ = speeds(tmp_path, 5, [(0, "M" * 50), (1, "M,-100,-100\r")])
    assert motors == [(0, 0)] + [(-255, -255)] * 4
