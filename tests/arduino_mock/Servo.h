// Stand-in for the Arduino Servo library: prints each angle it is told to hold.
#pragma once
#include "Arduino.h"

struct Servo {
  void attach(int) {}
  void write(int angle) { std::cerr << "servo " << angle << "\n"; }
};
