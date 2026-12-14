#include <SoftwareSerial.h>
#include "inputs.h"
#include "../../pins.h"
#include "../../protocol.h"

static SoftwareSerial rfid(PIN_RFID_RX, PIN_RFID_TX);
static uint8_t received = 0;
static bool enabled = false;

void inputsBegin() { rfid.begin(9600); rfid.stopListening(); }

void rfidEnable(bool on) {
  if (on == enabled) return;
  enabled = on;
  received = 0;
  if (on) rfid.listen(); else rfid.stopListening();
}

bool rfidRead(uint8_t *badge) {
  // TODO : vérifier le format de trame du lecteur sur sa datasheet
  while (rfid.available()) {
    badge[received++] = rfid.read();
    if (received == BADGE_LEN) { received = 0; return true; }
  }
  return false;
}

int8_t joystickDirectionX() {
  int v = analogRead(PIN_JOY_X);  // TODO : calibrer les seuils
  return v < 300 ? -1 : (v > 700 ? 1 : 0);
}
