from mapping.reading import parse_line
from sim.fake_arduino import Room, serial_lines
from tests.sketch_runner import run_sketch


def test_sketch_visits_the_same_sensors_and_angles_as_the_simulator(tmp_path):
    steps = 80    # more than one sweep up and back
    lines, servo_angles = run_sketch("sonar_scanner", tmp_path, steps)
    simulated = list(serial_lines(Room(), steps))
    assert lines[0] == simulated[0] == "READY"
    assert ([line.rsplit(",", 1)[0] for line in lines[1:]]
            == [line.rsplit(",", 1)[0] for line in simulated[1:]])
    readings = [parse_line(line) for line in lines[1:]]
    assert servo_angles[1:] == [reading.angle for reading in readings[::3]]


def test_sketch_turns_echo_times_into_centimeters(tmp_path):
    # Sensor 0 hears an echo at 100 cm, sensor 1 one that is too late, sensor 2 nothing.
    lines, _ = run_sketch("sonar_scanner", tmp_path, 1, [(3, 5800), (7, 26000)])
    assert lines[1:] == ["0,0,100", "1,0,0", "2,0,0"]
