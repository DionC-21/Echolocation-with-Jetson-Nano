// A tiny stand-in for the Arduino core, so a sketch can run on a computer.
// Text sent to Serial goes to standard output. Servo moves, pin writes and waits
// go to standard error, one per line.
#pragma once
#include <cstdlib>
#include <iostream>
#include <map>
#include <vector>

const int LOW = 0, HIGH = 1, INPUT = 0, OUTPUT = 1;
const int A0 = 14, A1 = 15, A2 = 16, A3 = 17;    // pin numbers on the Uno

inline std::map<int, int> pin_modes;
inline std::map<int, std::vector<unsigned long>> echoes;    // echo times to replay, per pin
inline std::map<int, size_t> next_echo;

inline void require_mode(int pin, int mode) {
  if (pin_modes.count(pin) && pin_modes[pin] == mode) return;
  std::cerr << "pin " << pin << " used without the right pinMode\n";
  std::exit(1);
}

inline void pinMode(int pin, int mode) { pin_modes[pin] = mode; }
inline void digitalWrite(int pin, int level) {
  require_mode(pin, OUTPUT);
  std::cerr << "pin " << pin << " " << level << "\n";
}
inline void analogWrite(int pin, int value) {
  require_mode(pin, OUTPUT);
  std::cerr << "pwm " << pin << " " << value << "\n";
}
inline void delay(unsigned long ms) { std::cerr << "wait " << ms << "\n"; }    // logged, not waited
inline void delayMicroseconds(unsigned int) {}

// Replays the pin's echo times in a loop; like the real one, gives 0 on a timeout.
inline unsigned long pulseIn(int pin, int, unsigned long timeout_us) {
  require_mode(pin, INPUT);
  const std::vector<unsigned long>& times = echoes[pin];
  if (times.empty()) return 0;
  unsigned long us = times[next_echo[pin]++ % times.size()];
  return us <= timeout_us ? us : 0;
}

struct MockSerial {
  void begin(unsigned long) {}
  template <class T> void print(T value) { std::cout << value; }
  template <class T> void println(T value) { std::cout << value << "\r\n"; }
};
inline MockSerial Serial;
