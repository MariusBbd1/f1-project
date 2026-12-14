// F1 Reaction Challenge - Arduino Uno, esclave I2C de la Raspberry Pi
#include <Arduino_FreeRTOS.h>
#include <queue.h>
#include <task.h>
#include <string.h>
#include "app.h"
#include "comm.h"
#include "src/drivers/button.h"
#include "src/drivers/lights.h"
#include "src/drivers/inputs.h"
#include "src/drivers/outputs.h"
#include "src/games/games.h"

QueueHandle_t cmdQueue, gameQueue, showQueue;
TaskHandle_t gameTask;

static void gameLoop(void *) {
  Params p;
  for (;;) {
    xQueueReceive(gameQueue, &p, portMAX_DELAY);
    Result r;
    memset(&r, 0, sizeof r);
    switch (p.game) {
      case GAME_START_F1: playStartF1(p, r); break;
      case GAME_CORNER:   playCorner(p, r);  break;
      case GAME_FLAGS:    playFlags(p, r);   break;
      case GAME_TRACK:    playTrack(p, r);   break;
      default:            r.flags = FLAG_NOT_IMPLEMENTED;
    }
    commPublishResult(p, r);
  }
}

// Badge puis choix du mode (gauche = entraînement, droite = compétition)
static void inputsTask(void *) {
  uint8_t badge[BADGE_LEN];
  for (;;) {
    State s = commState();
    rfidEnable(s == ST_WAIT_BADGE);
    if (s == ST_WAIT_BADGE && rfidRead(badge)) {
      commSetState(ST_CHOOSE_MODE);
    } else if (s == ST_CHOOSE_MODE) {
      int8_t d = joystickDirectionX();
      if (d) {
        commSetPlayer(badge, d < 0 ? MODE_TRAINING : MODE_COMPETITION);
        commSetState(ST_READY);
      }
    }
    vTaskDelay(1);  // environ 15 ms
  }
}

static void displayTask(void *) {
  Show s;
  for (;;)
    if (xQueueReceive(showQueue, &s, portMAX_DELAY) == pdTRUE) outputsShow(s);
}

void setup() {
  lightsBegin();
  buttonBegin();
  inputsBegin();
  outputsBegin();

  cmdQueue  = xQueueCreate(2, sizeof(Command));
  gameQueue = xQueueCreate(1, sizeof(Params));
  showQueue = xQueueCreate(2, sizeof(Show));
  commBegin();

  // Piles en octets ; à ajuster avec uxTaskGetStackHighWaterMark()
  xTaskCreate(commTask,    "comm", 128, NULL, 3, NULL);
  xTaskCreate(gameLoop,    "jeu",  160, NULL, 2, &gameTask);
  xTaskCreate(inputsTask,  "in",   128, NULL, 2, NULL);
  xTaskCreate(displayTask, "aff",  100, NULL, 1, NULL);
}

void loop() {}  // tâche oisive
