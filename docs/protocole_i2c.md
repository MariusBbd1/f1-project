# Protocole I2C

Arduino esclave à l'adresse `0x08`, bus à 100 kHz. Entiers sur 2 octets en petit-boutiste.
Chaque trame finit par le XOR des octets précédents. Références : `arduino/f1_slave/protocol.h` et `raspberry/i2c_link.py`.

## Ordres (Pi vers Arduino)

| Code | Nom | Données avant le XOR |
|---|---|---|
| 0x01 | RESET | aucune |
| 0x10 | START_GAME | seq, jeu, niveau, délai min (×100 ms), délai max (×100 ms), limite (×10 ms, 2 o) |
| 0x20 | SHOW | valeur (2 o), couleur, son |

## Lectures (écrire le code, puis lire)

| Code | Nom | Trame avant le XOR |
|---|---|---|
| 0x40 | STATUS | état, seq |
| 0x41 | PLAYER | badge (5 o), mode |
| 0x42 | RESULT | état, seq, jeu, drapeaux, temps ms (2 o), délai ms (2 o), réussis, erreurs, précision % |

- États : 0 attente badge, 1 choix du mode, 2 prêt, 3 préparation, 4 en jeu, 5 terminé.
- Jeux : 1 départ F1, 2 virage, 3 drapeaux, 4 trajectoire. Modes : 0 entraînement, 1 compétition.
- Drapeaux : 0x01 faux départ, 0x02 temps écoulé, 0x04 jeu non implémenté.
- START_GAME n'est accepté qu'à l'état prêt ou terminé. La Pi attend « terminé » avec le même `seq`.
