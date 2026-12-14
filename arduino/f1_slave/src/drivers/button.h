// Bouton de réaction sur D8 (ICP1) et chronomètre Timer1 (pas de 4 µs)
#pragma once
#include <stdint.h>

void buttonBegin();
void buttonArm();            // autorise la capture du prochain appui
void buttonDisarm();
bool buttonCaptured();
bool buttonIsDown();
uint32_t buttonCaptureTicks();
uint32_t timerTicks();       // à appeler interruptions coupées
#define TICKS_TO_MS(t) ((t) / 250UL)
