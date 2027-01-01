from tests.sketch_runner import run_events

# Sends back every character it receives, with the time it was read.
ECHO_SKETCH = """
void setup() { delay(5); }
void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    Serial.print(millis());
    Serial.print(' ');
    Serial.println((int)c);
  }
}
"""


def test_serial_text_arrives_at_its_time_on_the_pretend_clock(tmp_path):
    (tmp_path / "echo.ino").write_text(ECHO_SKETCH)
    lines, events = run_events(tmp_path / "echo", tmp_path, 10, commands=[(2, "A"), (8, "B")])
    # setup() takes 5 ms, so "A" is already waiting when loop() first looks.
    assert lines == ["5 65", "5 10", "8 66", "8 10"]    # 10 is the end of the line
    assert events == [["wait", "5"]] + [["wait", "1"]] * 10
