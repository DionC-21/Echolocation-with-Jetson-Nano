/*
  motor_driver.ino
  Runs the two drive motors through an L298N, from commands sent over USB serial.

  One command per line at 9600 baud:   M,<left>,<right>
  Each speed is a whole percent from -100 (full backward) to 100 (full forward).
  Example: M,50,-50 turns the vehicle clockwise on the spot.

  The motors stop if no valid command arrives for COMMAND_TIMEOUT_MS, so the
  sender must keep repeating the command. Lines that are not valid are ignored.

  Wiring: the same as motor_test.ino. Run that bench test first.
*/

const int LEFT = 0, RIGHT = 1;
const int SPEED_PINS[] = {5, 6};
const int FORWARD_PINS[] = {A0, A2};
const int BACKWARD_PINS[] = {A1, A3};

const unsigned long COMMAND_TIMEOUT_MS = 500;
const int MAX_LINE = 11;                  // the longest command is "M,-100,-100"

char line[MAX_LINE + 1];                  // one more for the 0 that ends the text
int length = 0;
unsigned long lastCommandMs = 0;
bool running = false;                     // true from a valid command until the timeout

// percent: -100 (full speed backward) to 100 (full speed forward), 0 = off.
void setMotor(int side, int percent) {
  digitalWrite(FORWARD_PINS[side], percent > 0 ? HIGH : LOW);
  digitalWrite(BACKWARD_PINS[side], percent < 0 ? HIGH : LOW);
  analogWrite(SPEED_PINS[side], abs(percent) * 255 / 100);
}

// Runs the command in `line`. Returns false, changing nothing, if it is not valid.
bool runCommand() {
  if (line[0] != 'M' || line[1] != ',') return false;
  char* start = line + 2;
  char* end;
  long left = strtol(start, &end, 10);
  if (end == start || *end != ',') return false;
  start = end + 1;
  long right = strtol(start, &end, 10);
  if (end == start || *end != 0) return false;
  if (left < -100 || left > 100 || right < -100 || right > 100) return false;
  setMotor(LEFT, left);
  setMotor(RIGHT, right);
  return true;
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
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      if (length < MAX_LINE) line[length] = c;
      if (length <= MAX_LINE) length++;   // ends above MAX_LINE if the line is too long
      continue;
    }
    if (length <= MAX_LINE) {
      line[length] = 0;
      if (runCommand()) {
        lastCommandMs = millis();
        running = true;
      }
    }
    length = 0;
  }

  if (running && millis() - lastCommandMs >= COMMAND_TIMEOUT_MS) {
    setMotor(LEFT, 0);
    setMotor(RIGHT, 0);
    running = false;
    Serial.println("TIMEOUT");
  }
}
