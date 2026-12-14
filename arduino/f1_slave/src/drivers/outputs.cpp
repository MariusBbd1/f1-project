#include <Arduino.h>
#include "outputs.h"
#include "../../pins.h"

void outputsBegin() { pinMode(PIN_BUZZER, OUTPUT); }

void outputsShow(const Show &s) {
  if (s.sound) tone(PIN_BUZZER, 880, 100);
  // TODO : s.value sur l'afficheur 4 chiffres (TM1637)
  // TODO : s.color sur la LED RGB chaînable et l'anneau (WS2813)
}
