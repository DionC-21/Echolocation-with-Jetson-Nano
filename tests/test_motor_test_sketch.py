from tests.sketch_runner import motor_holds, run_events

SPEED = 153    # 60% of 255


def test_runs_one_side_at_a_time_and_stops_after_each_move(tmp_path):
    lines, events = run_events("motor_test", tmp_path, 1)
    assert lines == ["READY", "left forward", "left backward",
                     "right forward", "right backward"]
    assert motor_holds(events)[:9] == [
        (0, 0, 3000),         # time to move your hands away
        (SPEED, 0, 1000), (0, 0, 1000),
        (-SPEED, 0, 1000), (0, 0, 1000),
        (0, SPEED, 1000), (0, 0, 1000),
        (0, -SPEED, 1000), (0, 0, 1000),
    ]
