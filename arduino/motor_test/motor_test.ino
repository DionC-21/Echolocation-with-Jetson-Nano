/*
  motor_test.ino
  Bench test for the L298N motor driver and the two drive motors.
  PUT THE VEHICLE ON A STAND FIRST, so the wheels turn in the air.

  Open Serial Monitor at 9600 baud. Each side runs forward, then backward, for
  one second, with a one second stop after each move. The moves repeat.

  WIRING (pins that sonar_scanner.ino leaves free)
    Left side:  ENA -> D5   IN1 -> A0   IN2 -> A1
    Right side: ENB -> D6   IN3 -> A2   IN4 -> A3
    Take the jumpers off ENA and ENB, or the speed cannot be changed.
    The motors need their own battery; its ground also goes to Arduino GND.
    Not D9 or D10 for speed: the Servo library turns off PWM on those two pins.
*/

const int LEFT = 0, RIGHT = 1;
const int SPEED_PINS[] = {5, 6};
const int FORWARD_PINS[] = {A0, A2};
const int BACKWARD_PINS[] = {A1, A3};

const int TEST_PERCENT = 60;
const unsigned long START_DELAY_MS = 3000;   // time to move your hands away
const unsigned long RUN_MS = 1000;
const unsigned long STOP_MS = 1000;

// percent: -100 (full speed backward) to 100 (full speed forward), 0 = off.
void setMotor(int side, int percent) {
  digitalWrite(FORWARD_PINS[side], percent > 0 ? HIGH : LOW);
  digitalWrite(BACKWARD_PINS[side], percent < 0 ? HIGH : LOW);
  analogWrite(SPEED_PINS[side], abs(percent) * 255 / 100);
}

void runOnce(const char* label, int side, int percent) {
  Serial.println(label);
  setMotor(side, percent);
  delay(RUN_MS);
  setMotor(side, 0);
  delay(STOP_MS);
}

void setup() {
  Serial.begin(9600);
  for (int side = LEFT; side <= RIGHT; side++) {
    pinMode(SPEED_PINS[side], OUTPUT);
    pinMode(FORWARD_PINS[side], OUTPUT);
    pinMode(BACKWARD_PINS[side], OUTPUT);
    setMotor(side, 0);
  }
  Serial.println("READY");
  delay(START_DELAY_MS);
}

void loop() {
  runOnce("left forward", LEFT, TEST_PERCENT);
  runOnce("left backward", LEFT, -TEST_PERCENT);
  runOnce("right forward", RIGHT, TEST_PERCENT);
  runOnce("right backward", RIGHT, -TEST_PERCENT);
}
