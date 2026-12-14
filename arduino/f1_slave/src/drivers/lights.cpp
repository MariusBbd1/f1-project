#include <Arduino.h>
#include "lights.h"

static const uint8_t PINS[5] = { 3, 9, 10, 11, 12 };

void lightsBegin() {
  for (uint8_t i = 0; i < 5; i++) pinMode(PINS[i], OUTPUT);
}

void lightsOn(uint8_t count) {
  for (uint8_t i = 0; i < 5; i++) digitalWrite(PINS[i], i < count);
}

void lightsOff() {
  PORTD &= ~_BV(PD3);
  PORTB &= ~(_BV(PB1) | _BV(PB2) | _BV(PB3) | _BV(PB4));
}
