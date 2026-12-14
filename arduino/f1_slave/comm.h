// Liaison I2C esclave et état partagé avec la Pi
#pragma once
#include "app.h"

void commBegin();
void commTask(void *);
State commState();
void commSetState(State s);
void commSetPlayer(const uint8_t *badge, Mode mode);
void commPublishResult(const Params &p, const Result &r);  // passe aussi à ST_DONE
