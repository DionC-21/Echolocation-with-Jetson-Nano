from tests.sketch_runner import run_sketch


def test_reports_echo_count_and_range_for_each_sensor(tmp_path):
    # Sensor 0 alternates 101 and 99 cm, sensor 1 misses every other ping.
    echoes = [(3, 101 * 58), (3, 99 * 58), (7, 50 * 58), (7, 0)]
    lines, servo_angles = run_sketch("sensor_test", tmp_path, 1, echoes)
    assert lines == [
        "sensor 0: 10/10 echoes, 99 to 101 cm",
        "sensor 1: 5/10 echoes, 50 to 50 cm",
        "sensor 2: 0/10 echoes",
    ]
    assert servo_angles == []


def test_every_loop_starts_a_fresh_count(tmp_path):
    lines, _ = run_sketch("sensor_test", tmp_path, 2, [(12, 5800)])
    assert lines[2] == lines[5] == "sensor 2: 10/10 echoes, 100 to 100 cm"
