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

## Running the Arduino sketch

1. Open `arduino/sonar_scanner/sonar_scanner.ino` in the Arduino IDE.
2. Select **Arduino Uno** and its port, then upload.
3. Open Serial Monitor at 9600 baud. You should see `READY`, then readings.
4. Close Serial Monitor before starting the Jetson's sensor service, since
   only one program can hold the serial port.

## Status

- [x] Sonar head firmware and wiring
- [ ] Docker services on the Jetson Nano (sensor reader, processing)
- [ ] Occupancy-grid mapping
- [ ] Drive motors and navigation

## Hardware

- NVIDIA Jetson Nano
- Arduino Uno
- 3x HC-SR04 ultrasonic sensors
- 1x micro servo (SG90 class)
- 5–6 V supply for the servo

## License

See [LICENSE](LICENSE).
