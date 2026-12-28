from tests.sketch_runner import run_sketch


def test_stops_at_each_angle_on_the_way_up_and_back(tmp_path):
    lines, _ = run_sketch("servo_test", tmp_path, 1)
    stops = [0, 45, 90, 135, 180, 135, 90, 45]
    assert lines == ["READY"] + [f"holding {angle}" for angle in stops]


def test_servo_only_moves_in_small_steps_inside_its_range(tmp_path):
    _, angles = run_sketch("servo_test", tmp_path, 3)
    assert min(angles) == 0 and max(angles) == 180
    assert all(abs(b - a) == 5 for a, b in zip(angles, angles[1:]))
