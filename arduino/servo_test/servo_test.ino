/*
  servo_test.ino
  Bench test for the servo that turns the sonar platform. No sensors needed.

  Open Serial Monitor at 9600 baud. The platform stops at each angle below for
  two seconds, so you can check where it points and how tight the wires are.
  If READY shows up again, the Arduino reset: check the servo's power supply.
  If the wires pull tight, write down the last good angle and use it for
  ANGLE_MIN or ANGLE_MAX in sonar_scanner.ino.
*/

#include <Servo.h>

const int SERVO_PIN = 9;                 // same pin as sonar_scanner.ino
const int STOPS[] = {0, 45, 90, 135, 180, 135, 90, 45};
const int NUM_STOPS = sizeof(STOPS) / sizeof(STOPS[0]);
const int STEP_DEG = 5;                  // same step as sonar_scanner.ino
const unsigned long STEP_MS = 80;        // same settle time as sonar_scanner.ino
const unsigned long HOLD_MS = 2000;

Servo head;
int angle = 0;

// Walks to the target in small steps, the way the scanner moves the platform.
void turnTo(int target) {
  while (angle != target) {
    angle += (target > angle) ? STEP_DEG : -STEP_DEG;
    head.write(angle);
    delay(STEP_MS);
  }
}

void setup() {
  Serial.begin(9600);
  head.attach(SERVO_PIN);
  head.write(angle);
  delay(800);
  Serial.println("READY");
}

void loop() {
  for (int i = 0; i < NUM_STOPS; i++) {
    turnTo(STOPS[i]);
    Serial.print("holding ");
    Serial.println(angle);
    delay(HOLD_MS);
  }
}
