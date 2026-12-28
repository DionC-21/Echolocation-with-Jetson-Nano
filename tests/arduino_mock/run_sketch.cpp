// Runs a sketch on a computer: setup() once, then loop() the given number of times.
// Usage: run_sketch LOOPS [ECHO_PIN MICROSECONDS]...   (repeat a pin to queue echoes)
#include "Arduino.h"
#include SKETCH    // path of the .ino file, set by the compiler's -D option

int main(int argc, char** argv) {
  for (int i = 2; i + 1 < argc; i += 2)
    echoes[std::atoi(argv[i])].push_back(std::strtoul(argv[i + 1], nullptr, 10));
  setup();
  for (int i = 0; i < std::atoi(argv[1]); i++) loop();
}
