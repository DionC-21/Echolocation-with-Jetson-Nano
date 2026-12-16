/*
  sonar_scanner.ino
  Echolocation-with-Jetson-Nano: rotating sonar head (a low-cost "lidar")

  Three HC-SR04 ultrasonic sensors sit on a round platform, facing outward
  120 degrees apart (a triangle). One micro servo turns the platform back and
  forth through its full range. Because the sensors are 120 degrees apart,
  one sweep covers the full 360 degrees around the vehicle.

  One line per reading goes to the Jetson Nano over USB serial at 9600 baud:

      <sensor>,<angle>,<distance_cm>

      sensor       0, 1 or 2 (mounted at 0, 120 and 240 degrees on the platform)
      angle        servo angle in degrees (0-180)
      distance_cm  whole centimeters; 0 means no echo came back

  Direction a reading points, measured from the platform's zero mark:
      bearing = (angle + 120 * sensor) % 360
  Set SEND_BEARING to true to send that bearing (0-359) in place of the servo angle.

  WIRING (Arduino Uno)
    Sensor 0:  TRIG -> D2    ECHO -> D3
    Sensor 1:  TRIG -> D4    ECHO -> D7
    Sensor 2:  TRIG -> D8    ECHO -> D12
    All three: VCC  -> 5V    GND  -> GND
    Servo:     signal (orange/yellow) -> D9
               red   -> external 5-6 V supply (+)
               brown -> external supply (-), which must also connect to Arduino GND

  Free for the L298N motor driver later: D5, D6, D10, D11, A0-A3.
  Free for I2C parts later: A4, A5.
*/

#include <Servo.h>

const unsigned long BAUD = 9600;       // must match SERIAL_BAUD in docker-compose.yml
const bool SEND_BEARING = false;       // false: send servo angle (0-180). true: send bearing (0-359)

const int NUM_SENSORS = 3;
const int TRIG_PINS[NUM_SENSORS] = {2, 4, 8};
const int ECHO_PINS[NUM_SENSORS] = {3, 7, 12};
const int SENSOR_OFFSET_DEG = 120;     // angle between neighboring sensors on the platform
const int SERVO_PIN = 9;

const int ANGLE_MIN  = 0;              // raise this (or lower ANGLE_MAX) if the wires pull tight
const int ANGLE_MAX  = 180;
const int ANGLE_STEP = 5;              // the HC-SR04 beam is about 15 degrees wide, so 5 is plenty

const unsigned long SERVO_SETTLE_MS = 80;      // time for the platform to stop moving
const unsigned long ECHO_TIMEOUT_US = 25000;   // about 4 m there and back
const unsigned long PING_GAP_MS     = 15;      // lets one sensor's echo fade before the next fires

Servo head;
int angle = ANGLE_MIN;
int dir = 1;                           // 1 = sweeping up, -1 = sweeping back

// Fires one sensor and returns the distance in whole cm (0 = no echo).
int readDistanceCm(int i) {
  digitalWrite(TRIG_PINS[i], LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PINS[i], HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PINS[i], LOW);

  unsigned long us = pulseIn(ECHO_PINS[i], HIGH, ECHO_TIMEOUT_US);
  if (us == 0) return 0;               // timed out
  return (int)(us / 58UL);             // sound takes about 58 microseconds per cm, there and back
}

void setup() {
  Serial.begin(BAUD);

  for (int i = 0; i < NUM_SENSORS; i++) {
    pinMode(TRIG_PINS[i], OUTPUT);
    digitalWrite(TRIG_PINS[i], LOW);
    pinMode(ECHO_PINS[i], INPUT);
  }

  head.attach(SERVO_PIN);
  head.write(ANGLE_MIN);
  delay(800);                          // let the platform swing to the start position

  Serial.println("READY");             // if this shows up mid-run, the Arduino reset (check servo power)
}

void loop() {
  // 1. Turn the platform to the current angle and let it settle.
  head.write(angle);
  delay(SERVO_SETTLE_MS);

  // 2. Fire the three sensors one at a time so they don't hear each other.
  for (int i = 0; i < NUM_SENSORS; i++) {
    int cm = readDistanceCm(i);
    int reported = SEND_BEARING ? (angle + SENSOR_OFFSET_DEG * i) % 360 : angle;

    Serial.print(i);
    Serial.print(',');
    Serial.print(reported);
    Serial.print(',');
    Serial.println(cm);
    delay(PING_GAP_MS);
  }

  // 3. Step to the next angle, reversing at each end of the sweep.
  angle += dir * ANGLE_STEP;
  if (angle >= ANGLE_MAX) { angle = ANGLE_MAX; dir = -1; }
  if (angle <= ANGLE_MIN) { angle = ANGLE_MIN; dir = 1; }
}
