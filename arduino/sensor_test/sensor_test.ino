/*
  sensor_test.ino
  Bench test for the three HC-SR04 sensors. The servo stays still.

  Put a flat object at a distance you measured, facing one sensor, and open
  Serial Monitor at 9600 baud. Every round prints one line per sensor:

      sensor 0: 10/10 echoes, 99 to 101 cm

  Few echoes point to a loose wire or a bad angle. A wide range means the
  readings are noisy. Uses the same pins as sonar_scanner.ino.
*/

const int NUM_SENSORS = 3;
const int TRIG_PINS[NUM_SENSORS] = {2, 4, 8};
const int ECHO_PINS[NUM_SENSORS] = {3, 7, 12};

const int PINGS = 10;                          // pings per sensor in each round
const unsigned long ECHO_TIMEOUT_US = 25000;   // same limit as sonar_scanner.ino
const unsigned long PING_GAP_MS = 60;          // lets the last echo die out first

// Fires one sensor and returns the distance in whole cm (0 = no echo).
int readDistanceCm(int i) {
  digitalWrite(TRIG_PINS[i], LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PINS[i], HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PINS[i], LOW);
  return (int)(pulseIn(ECHO_PINS[i], HIGH, ECHO_TIMEOUT_US) / 58UL);
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < NUM_SENSORS; i++) {
    pinMode(TRIG_PINS[i], OUTPUT);
    pinMode(ECHO_PINS[i], INPUT);
  }
}

void loop() {
  for (int i = 0; i < NUM_SENSORS; i++) {
    int echoes = 0, nearest = 0, farthest = 0;
    for (int ping = 0; ping < PINGS; ping++) {
      int cm = readDistanceCm(i);
      delay(PING_GAP_MS);
      if (cm == 0) continue;
      if (echoes == 0 || cm < nearest) nearest = cm;
      if (cm > farthest) farthest = cm;
      echoes++;
    }
    Serial.print("sensor ");
    Serial.print(i);
    Serial.print(": ");
    Serial.print(echoes);
    Serial.print("/");
    Serial.print(PINGS);
    Serial.print(" echoes");
    if (echoes > 0) {
      Serial.print(", ");
      Serial.print(nearest);
      Serial.print(" to ");
      Serial.print(farthest);
      Serial.print(" cm");
    }
    Serial.println("");
  }
}
