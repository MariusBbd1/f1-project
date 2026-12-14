# Câblage proposé (non testé sur le matériel)

| Périphérique | Broche Arduino Uno |
|---|---|
| Bouton Grove | D8 (ICP1, ne pas déplacer) |
| Lecteur RFID 125 kHz (sortie UART) | D7 |
| Joystick X / Y | A0 / A1 |
| LED RGB chaînable (CLK / DATA) | A2 / A3 |
| Buzzer | D2 |
| Afficheur 4 chiffres (CLK / DIO) | D4 / D5 |
| Anneau 20 LED WS2813 | D6 |
| 5 LED rouges + résistances | D3, D9, D10, D11, D12 |
| I2C SDA / SCL | A4 / A5, vers Pi GPIO2 / GPIO3 |

- **Adaptateur de niveau 5 V / 3,3 V obligatoire** sur SDA et SCL, masse commune.
- L'écran OLED 96×96 est branché sur le bus I2C de la Pi.
- Anneau : jusqu'à environ 1 A à pleine puissance ; limiter la luminosité ou alimenter à part.
