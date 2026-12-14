// Les 5 LED rouges du départ : D3 (PD3), D9 à D12 (PB1 à PB4)
#pragma once
#include <stdint.h>

void lightsBegin();
void lightsOn(uint8_t count);  // allume les `count` premières
void lightsOff();              // extinction simultanée (accès direct aux ports)
