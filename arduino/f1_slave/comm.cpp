#include <Arduino.h>
#include <Wire.h>
#include <string.h>
#include "comm.h"

// Trames prêtes à l'envoi : l'ISR ne fait que les copier, elle ne bloque jamais.
static uint8_t statusFrame[STATUS_LEN];
static uint8_t playerFrame[PLAYER_LEN];
static uint8_t resultFrame[RESULT_LEN];
static volatile uint8_t selected = REG_STATUS;

static uint8_t checksum(const uint8_t *d, uint8_t n) {
  uint8_t x = 0;
  while (n--) x ^= *d++;
  return x;
}

static void seal(uint8_t *f, uint8_t len) { f[len - 1] = checksum(f, len - 1); }

static void onReceive(int n) {
  Command c;
  c.len = 0;
  while (Wire.available()) {
    uint8_t b = Wire.read();
    if (c.len < CMD_MAX_LEN) c.data[c.len++] = b;
  }
  if (n == 1) selected = c.data[0];
  else if (n >= 2 && n <= CMD_MAX_LEN) xQueueSendFromISR(cmdQueue, &c, NULL);
}

static void onRequest() {
  if (selected == REG_PLAYER)      Wire.write(playerFrame, PLAYER_LEN);
  else if (selected == REG_RESULT) Wire.write(resultFrame, RESULT_LEN);
  else                             Wire.write(statusFrame, STATUS_LEN);
}

void commBegin() {
  commSetState(ST_WAIT_BADGE);
  Wire.begin(I2C_ADDRESS);
  digitalWrite(SDA, LOW);  // coupe les résistances de tirage internes (5 V)
  digitalWrite(SCL, LOW);
  Wire.onReceive(onReceive);
  Wire.onRequest(onRequest);
}

State commState() { return (State)statusFrame[0]; }

void commSetState(State s) {
  taskENTER_CRITICAL();
  statusFrame[0] = s;
  seal(statusFrame, STATUS_LEN);
  taskEXIT_CRITICAL();
}

void commSetPlayer(const uint8_t *badge, Mode mode) {
  taskENTER_CRITICAL();
  memcpy(playerFrame, badge, BADGE_LEN);
  playerFrame[BADGE_LEN] = mode;
  seal(playerFrame, PLAYER_LEN);
  taskEXIT_CRITICAL();
}

void commPublishResult(const Params &p, const Result &r) {
  taskENTER_CRITICAL();
  uint8_t *f = resultFrame;
  f[0] = ST_DONE;        f[1] = p.seq;            f[2] = p.game;       f[3] = r.flags;
  f[4] = r.timeMs & 0xFF;  f[5] = r.timeMs >> 8;
  f[6] = r.delayMs & 0xFF; f[7] = r.delayMs >> 8;
  f[8] = r.hits;         f[9] = r.errors;         f[10] = r.precision;
  seal(f, RESULT_LEN);
  statusFrame[0] = ST_DONE;
  seal(statusFrame, STATUS_LEN);
  taskEXIT_CRITICAL();
}

static void handle(const Command &c) {
  if (checksum(c.data, c.len - 1) != c.data[c.len - 1]) return;  // trame corrompue
  switch (c.data[0]) {
    case CMD_RESET:
      commSetState(ST_WAIT_BADGE);
      break;
    case CMD_START_GAME: {
      if (c.len != 9) return;
      if (commState() != ST_READY && commState() != ST_DONE) return;
      Params p = { c.data[1], c.data[2], c.data[3], c.data[4], c.data[5],
                   (uint16_t)(c.data[6] | (c.data[7] << 8)) };
      taskENTER_CRITICAL();
      statusFrame[0] = ST_PREPARING;
      statusFrame[1] = p.seq;
      seal(statusFrame, STATUS_LEN);
      taskEXIT_CRITICAL();
      xQueueSend(gameQueue, &p, 0);
      break;
    }
    case CMD_SHOW: {
      if (c.len != 6) return;
      Show s = { (uint16_t)(c.data[1] | (c.data[2] << 8)), c.data[3], c.data[4] };
      xQueueSend(showQueue, &s, 0);
      break;
    }
  }
}

void commTask(void *) {
  Command c;
  for (;;)
    if (xQueueReceive(cmdQueue, &c, portMAX_DELAY) == pdTRUE) handle(c);
}
