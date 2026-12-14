// Lecteur RFID 125 kHz et joystick
#pragma once
#include <stdint.h>

void inputsBegin();
void rfidEnable(bool on);           // coupé pendant les jeux
bool rfidRead(uint8_t *badge);      // vrai quand BADGE_LEN octets sont reçus
int8_t joystickDirectionX();        // -1 gauche, 0 centre, +1 droite
