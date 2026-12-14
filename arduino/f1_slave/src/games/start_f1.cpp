#include <Arduino.h>
#include "games.h"
#include "../drivers/button.h"
#include "../drivers/lights.h"
#include "../../comm.h"

#define LIGHT_STEP_MS 1000
#define DEFAULT_LIMIT_10MS 200  // 2 s

static void sleepMs(uint16_t ms) { vTaskDelay(ms / portTICK_PERIOD_MS); }

void playStartF1(const Params &p, Result &r) {
  ulTaskNotifyTake(pdTRUE, 0);
  randomSeed(micros());
  r.delayMs = random(p.delayMin, p.delayMax + 1) * 100U;

  buttonArm();
  bool early = buttonIsDown();
  for (uint8_t i = 1; i <= 5; i++) { lightsOn(i); sleepMs(LIGHT_STEP_MS); }
  sleepMs(r.delayMs);

  noInterrupts();  // extinction et départ du chronomètre au même instant
  early = early || buttonCaptured() || buttonIsDown();
  lightsOff();
  uint32_t start = timerTicks();
  interrupts();

  if (early) {
    r.flags |= FLAG_FALSE_START;
    r.errors = 1;
  } else {
    commSetState(ST_RUNNING);
    uint16_t limit = p.limit10ms ? p.limit10ms : DEFAULT_LIMIT_10MS;
    ulTaskNotifyTake(pdTRUE, (limit * 10UL) / portTICK_PERIOD_MS);
    if (buttonCaptured()) {
      r.timeMs = TICKS_TO_MS(buttonCaptureTicks() - start);
      r.hits = 1;
    } else {
      r.flags |= FLAG_TIMEOUT;
      r.errors = 1;
    }
  }
  buttonDisarm();
}
