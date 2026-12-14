#include <Arduino.h>
#include "button.h"
#include "../../app.h"
#include "../../pins.h"

static volatile uint16_t overflows = 0;
static volatile uint32_t captured = 0;
static volatile bool hasCapture = false;

ISR(TIMER1_OVF_vect) { overflows++; }

// La capture matérielle fige l'instant de l'appui, même si l'interruption est retardée.
ISR(TIMER1_CAPT_vect) {
  uint16_t icr = ICR1;
  uint16_t ovf = overflows;
  if ((TIFR1 & _BV(TOV1)) && icr < 0x8000) ovf++;
  captured = ((uint32_t)ovf << 16) | icr;
  hasCapture = true;
  TIMSK1 &= ~_BV(ICIE1);  // seul le premier front compte (anti-rebond)
  if (gameTask) vTaskNotifyGiveFromISR(gameTask, NULL);
}

void buttonBegin() {
  pinMode(PIN_BUTTON, INPUT);  // module Grove : niveau haut à l'appui
  TCCR1A = 0;
  TCCR1B = _BV(ICNC1) | _BV(ICES1) | _BV(CS11) | _BV(CS10);  // front montant, /64
  TIMSK1 = _BV(TOIE1);
}

void buttonArm() {
  noInterrupts();
  hasCapture = false;
  TIFR1 = _BV(ICF1);
  TIMSK1 |= _BV(ICIE1);
  interrupts();
}

void buttonDisarm() { TIMSK1 &= ~_BV(ICIE1); }
bool buttonCaptured() { return hasCapture; }
bool buttonIsDown() { return digitalRead(PIN_BUTTON) == HIGH; }

uint32_t buttonCaptureTicks() {
  noInterrupts();
  uint32_t t = captured;
  interrupts();
  return t;
}

uint32_t timerTicks() {
  uint16_t t = TCNT1;
  uint16_t ovf = overflows;
  if ((TIFR1 & _BV(TOV1)) && t < 0x8000) ovf++;
  return ((uint32_t)ovf << 16) | t;
}
