// Branchements proposés (voir docs/cablage.md)
#pragma once
#include <Arduino.h>

#define PIN_BUZZER      2
#define PIN_DISPLAY_CLK 4
#define PIN_DISPLAY_DIO 5
#define PIN_RING        6
#define PIN_RFID_RX     7
#define PIN_BUTTON      8    // ICP1 : ne pas déplacer
#define PIN_RFID_TX     13   // non câblé, exigé par SoftwareSerial
#define PIN_JOY_X       A0
#define PIN_JOY_Y       A1
#define PIN_RGB_CLK     A2
#define PIN_RGB_DATA    A3
// I2C : SDA = A4, SCL = A5
// LED rouges : D3, D9, D10, D11, D12
