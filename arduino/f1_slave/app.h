// Objets partagés entre les tâches
#pragma once
#include <Arduino_FreeRTOS.h>
#include <queue.h>
#include <task.h>
#include "protocol.h"

struct Command { uint8_t len; uint8_t data[CMD_MAX_LEN]; };
struct Show    { uint16_t value; uint8_t color; uint8_t sound; };
struct Params  { uint8_t seq, game, level, delayMin, delayMax; uint16_t limit10ms; };
struct Result  { uint8_t flags; uint16_t timeMs, delayMs; uint8_t hits, errors, precision; };

extern QueueHandle_t cmdQueue;    // ISR I2C -> T_Comm
extern QueueHandle_t gameQueue;   // T_Comm  -> T_Jeu
extern QueueHandle_t showQueue;   // T_Comm / T_Jeu -> T_Affichage
extern TaskHandle_t  gameTask;    // notifiée par la capture du bouton
