# Echolocation-with-Jetson-Nano

An autonomous ground vehicle that senses its surroundings with ultrasonic
echoes instead of a camera or lidar. An Arduino Uno runs a rotating sonar head
and streams range readings to a Jetson Nano, where Docker services process
them.

## How it works

Three HC-SR04 ultrasonic sensors sit on a round platform, facing outward
120° apart. One micro servo turns the platform through 180° and back. Because
the sensors are 120° apart, each sweep covers the full 360° around the
vehicle, like a low-cost lidar.

```
3x HC-SR04 on a servo-turned platform
        |
   Arduino Uno   (arduino/sonar_scanner)
        |  USB serial, 9600 baud:  sensor,angle,distance_cm
   Jetson Nano   (Docker services)
```

## Wiring

![Wiring diagram](docs/wiring.png)

| Part | Arduino pin |
|---|---|
| Sensor 0 | TRIG D2, ECHO D3 |
| Sensor 1 | TRIG D4, ECHO D7 |
| Sensor 2 | TRIG D8, ECHO D12 |
| All sensors | VCC to 5V, GND to GND |
| Servo signal | D9 |

- Power the servo from its own 5–6 V supply, not the Arduino's 5V pin, and
  connect that supply's ground to Arduino GND.
- Eight wires run up to the platform (5V, GND, three TRIG, three ECHO). Leave
  a slack loop so they don't pull tight at the ends of the sweep.

## Serial output

One line per reading:

```
<sensor>,<angle>,<distance_cm>
0,45,120
```

| Field | Meaning |
|---|---|
| `sensor` | 0, 1 or 2 (mounted at 0°, 120° and 240° on the platform) |
| `angle` | servo angle, 0–180° |
| `distance_cm` | whole centimeters; 0 means no echo came back |

The direction a reading points, measured from the platform's zero mark:

```
bearing = (angle + 120 * sensor) % 360
```

Set `SEND_BEARING` to `true` in the sketch to send that bearing in place of
the servo angle.

## Bench tests

Three small sketches check the parts one at a time before the full programs
run. Upload each one like the main sketch (steps below) and open Serial
Monitor at 9600 baud.

**Sensors** (`arduino/sensor_test/sensor_test.ino`): the servo stays still.
Put a flat object at a distance you measured with a tape, facing one sensor.
Each round fires every sensor ten times and prints lines in this form:

```
sensor 0: 10/10 echoes, 99 to 101 cm
```

| What you see | What to check |
|---|---|
| `0/10 echoes` | wiring of that sensor, and that something is within about 4 m |
| only some echoes | loose wires, or an object that is slanted or soft |
| steady but wrong distance | measure again from the front of the sensor |

**Servo** (`arduino/servo_test/servo_test.ino`): the platform holds 0°, 45°,
90°, 135° and 180° for two seconds each, then goes back the same way.

| What you see | What to check |
|---|---|
| `READY` appears again | the Arduino reset: check the servo's power supply |
| wires pull tight at one end | set `ANGLE_MIN` or `ANGLE_MAX` in `sonar_scanner.ino` to the last good angle |

**Motors** (`arduino/motor_test/motor_test.ino`): put the vehicle on a stand
first, so the wheels turn in the air. Each side runs forward and backward for
one second at 60% speed, and the name of the move is printed as it starts.
The wiring for the L298N driver is at the top of the sketch.

| What you see | What to check |
|---|---|
| a wheel turns the wrong way | swap that motor's two wires on the L298N |
| the left and right sides are mixed up | swap the two motors on the L298N |
| a motor hums but does not turn | the motor battery, or raise `TEST_PERCENT` |

## Running the Arduino sketch

1. Open `arduino/sonar_scanner/sonar_scanner.ino` in the Arduino IDE.
2. Select **Arduino Uno** and its port, then upload.
3. Open Serial Monitor at 9600 baud. You should see `READY`, then readings.
4. Close Serial Monitor before starting the Jetson's sensor service, since
   only one program can hold the serial port.

## Running without the hardware

The Python code runs on any computer with Python 3.8 or newer. A simulator
stands in for the Arduino: it places the sonar head in a rectangular room,
which can also hold box-shaped obstacles, and prints the lines the real
sketch would send.

```
python3 -m tools.run_sim
```

That prints `READY` and then one full sweep (37 servo steps, three readings
each). Options:

| Option | Meaning | Default |
|---|---|---|
| `--steps` | servo steps to simulate | 37 (one sweep) |
| `--width`, `--depth` | room size in cm | 300, 200 |
| `--x`, `--y` | where the sonar head stands, in cm | middle of the room |
| `--box X,Y,WIDTH,DEPTH` | add a box obstacle; can be given more than once | no boxes |
| `--delay` | seconds to wait between lines | 0 |

For example, a head near one corner of a 4 m by 3 m room, saved to a file:

```
python3 -m tools.run_sim --width 400 --depth 300 --x 60 --y 60 > scan.txt
```

A wall more than 431 cm away reads 0, the same as the sketch when no echo
comes back in time.

### Adding obstacles

`--box` puts a box on the floor. Its four numbers are in cm: the x and y of
the corner nearest the room's (0, 0) corner, then its size along x and along
y. The sonar head cannot stand inside a box. Each simulated sensor reads the
nearest wall or box along one straight line.

```
python3 -m tools.run_sim --width 110 --depth 70 --box 80,20,20,20 | python3 -m tools.show_map -
```

```
############
#..........#
#..........#
#.....H.#.
#.......#
#.......#
#..........
###########
34 occupied and 52 free cells of 10 cm, from 111 echoes (0 readings with no echo, 1 lines skipped)
```

The three `#` to the right of the head are the side of the box facing it.
The cells behind the box stay blank: no pulse reached them, so the map
leaves them unknown instead of calling them free.

## Radar view

`tools/plot_scan.py` draws a top-down picture of a scan: a dot for each echo
and a gray line for each direction where no echo came back, since that
direction is unknown rather than empty. It needs `matplotlib`:

```
python3 -m pip install matplotlib
python3 -m tools.run_sim > scan.txt
python3 -m tools.plot_scan scan.txt --out radar.png
```

Use `-` in place of the file name to read the lines from standard input.

## Text map

`tools/show_map.py` builds an occupancy grid from a scan and prints it in the
terminal. It needs nothing beyond Python, so it also works over SSH on the
Jetson:

```
python3 -m tools.run_sim --width 110 --depth 70 > scan.txt
python3 -m tools.show_map scan.txt
```

```
############
#..........#
#..........#
#.....H....#
#..........#
#..........#
#..........#
############
36 occupied and 60 free cells of 10 cm, from 111 echoes (0 readings with no echo, 1 lines skipped)
```

| Symbol | Meaning |
|---|---|
| `#` | occupied: an echo came from this cell |
| `.` | free: a pulse passed through this cell |
| blank | unknown: no reading says anything about this cell |
| `H` | the sonar head |

Only the measured part of the grid is printed. Options:

| Option | Meaning | Default |
|---|---|---|
| `--cell` | width of one map cell in cm | 10 |
| `--size` | how far the map reaches from the head in cm | 450 |
| `--full` | print the whole grid, including the unknown border | off |

Use `-` in place of the file name to read the lines from standard input.

## Safety stop

`drive/guard.py` checks each driving command against the last scan before it
becomes wheel speeds. It is not connected to motors yet.

| Situation | Result |
|---|---|
| path in the driving direction is clear | the command runs |
| something is within 40 cm in a 30 cm wide strip | stop |
| no echo that way, or it was never measured | stop, since it is unknown |
| the scan finished more than 2 seconds ago | stop |
| turning on the spot, with a fresh scan | the command runs, so the vehicle can turn away |

Distances are measured from the sonar head, not the front bumper. Curves are
rejected, because they leave the strip that was checked.

`tests/test_vehicle.py` tries it in the simulator: a vehicle that drives
straight at a box hits it without the safety stop, and halts 30 to 40 cm away
with it. The simulated vehicle has no body size and its wheels never slip.

## Motor commands

`arduino/motor_driver/motor_driver.ino` runs the two drive motors through an
L298N driver. It takes one command per line at 9600 baud, with the speed of
each side as a whole percent from -100 (backward) to 100 (forward):

```
M,<left>,<right>
M,50,50
```

Two things stop the motors: the command `M,0,0`, and half a second without a
valid command (the sketch then prints `TIMEOUT`). The second one covers a
crashed program or a pulled USB cable, and it means the sender has to keep
repeating its command. Lines that are not valid are ignored.

`drive/motor_line.py` writes that line from the wheel speeds the safety stop
allows. A test sends its lines to the real sketch on the mock Arduino and
checks the motor pins. Nothing in the repo opens the serial port for driving
yet.

An Arduino runs one sketch at a time, so this sketch and the sonar scanner
cannot share one board yet. The logic is tested on the mock Arduino, but it
has not been run with real motors.

## Tests

The tests cover the line parser, the bearing and x, y math, the scan
collector, the occupancy grid, the simulator and the command-line tools. They need `pytest`
(the plot tests are skipped when `matplotlib` is not installed):

```
python3 -m pip install pytest
python3 -m pytest
```

The sketch tests compile the Arduino code with `g++` against a small mock of
the Arduino core (`tests/arduino_mock/`) and check the lines it prints. They
are skipped when `g++` is not installed. They check the logic only, not the
wiring or the timing of the real parts.

GitHub Actions runs the same tests on every push to `main` and on pull
requests, on Python 3.8 (the oldest version supported here) and 3.12 (see
`.github/workflows/tests.yml`).

## Code layout

| Path | What it does |
|---|---|
| `arduino/sonar_scanner/` | firmware that sweeps the servo and prints readings |
| `arduino/sensor_test/` | bench test: echo count and distance range for each sensor |
| `arduino/servo_test/` | bench test: holds the servo at five angles |
| `arduino/motor_test/` | bench test: runs each drive motor forward and backward |
| `arduino/motor_driver/` | firmware that runs the drive motors from serial commands |
| `mapping/reading.py` | parses one serial line into a `Reading` |
| `mapping/geometry.py` | turns a reading into a bearing and an x, y point in cm |
| `mapping/scan.py` | collects serial lines into points and no-echo bearings |
| `mapping/grid.py` | occupancy grid: marks cells free, occupied or unknown from a scan |
| `drive/safety.py` | says if the path ahead is clear, blocked or unknown, from a scan |
| `drive/wheels.py` | turns a forward and a turning speed into left and right wheel speeds |
| `drive/guard.py` | safety stop: cancels a driving command unless the path is known to be clear |
| `drive/motor_line.py` | writes wheel speeds as the serial command for the motor driver sketch |
| `sim/fake_arduino.py` | simulated room, with optional box obstacles, that produces the same serial lines |
| `sim/vehicle.py` | simulated two-wheel vehicle that scans and moves around the room |
| `tools/run_sim.py` | command-line runner for the simulator |
| `tools/plot_scan.py` | draws a radar view of a scan as a PNG |
| `tools/show_map.py` | prints the occupancy grid of a scan as text |
| `tests/` | unit tests |

## Status

- [x] Sonar head firmware and wiring
- [x] Serial line parser and x, y conversion, with unit tests
- [x] Simulator for working without the hardware
- [x] Occupancy-grid mapping, with a radar plot and a text map
- [ ] Docker services on the Jetson Nano (sensor reader, processing)
- [x] Safety check and safety stop (logic only, not connected to motors)
- [ ] Drive motors and navigation

## Hardware

- NVIDIA Jetson Nano
- Arduino Uno
- 3x HC-SR04 ultrasonic sensors
- 1x micro servo (SG90 class)
- 5–6 V supply for the servo

## License

See [LICENSE](LICENSE).
