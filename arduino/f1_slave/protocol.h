// Protocole I2C entre la Raspberry Pi (maître) et l'Arduino (esclave).
// Toute modification doit être reportée dans raspberry/i2c_link.py.
#pragma once
#include <stdint.h>

#define I2C_ADDRESS 0x08

// Ordres (Pi -> Arduino) : [code, données..., XOR]
#define CMD_RESET      0x01  // aucune donnée
#define CMD_START_GAME 0x10  // seq, jeu, niveau, délai min (x100 ms), délai max (x100 ms), limite (x10 ms, 2 o)
#define CMD_SHOW       0x20  // valeur (2 o), couleur, son

// Lectures : la Pi écrit le code (1 octet) puis lit la trame, terminée par un XOR
#define REG_STATUS 0x40  // état, seq, XOR
#define REG_PLAYER 0x41  // badge (5 o), mode, XOR
#define REG_RESULT 0x42  // état, seq, jeu, drapeaux, temps (2 o), délai (2 o), réussis, erreurs, précision, XOR

#define CMD_MAX_LEN 9
#define STATUS_LEN  3
#define PLAYER_LEN  7
#define RESULT_LEN  12
#define BADGE_LEN   5

enum State : uint8_t { ST_WAIT_BADGE, ST_CHOOSE_MODE, ST_READY, ST_PREPARING, ST_RUNNING, ST_DONE };
enum Game  : uint8_t { GAME_START_F1 = 1, GAME_CORNER, GAME_FLAGS, GAME_TRACK };
enum Mode  : uint8_t { MODE_TRAINING, MODE_COMPETITION };

#define FLAG_FALSE_START     0x01
#define FLAG_TIMEOUT         0x02
#define FLAG_NOT_IMPLEMENTED 0x04
