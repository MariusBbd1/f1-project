# F1 Reaction Challenge — contexte pour Claude

Projet de cours « OS embarqués pour l'Edge Computing » (SI5/M2, Université Côte d'Azur, 2026-2027).
Dépôt de travail principal. Répondre en français. Code proposé directement dans le dépôt.

## Exigences du cours
- Arduino « smart sensor/actuator », autonome, sous **FreeRTOS** (priorités, files/sémaphores justifiés).
- Arduino **esclave I2C**, réponses non bloquantes ; Raspberry Pi **maître**.
- Pi : passerelle légère (services minimaux ou conteneurs), traduit vers MQTT ou HTTP.
- Rendu avant le **17/01/2027 à 22 h** : article scientifique PDF, 10 pages au maximum, avec noms de l'équipe, lien Git, introduction (contexte, exigences), solution proposée (matériel, logiciel, déploiement, analyse critique), implémentation et résultats, conclusion (répartition, perspectives).
- Objet du courriel : commence par `[IoT-CPS-EdgeComp]`. Présentation orale en semaine 8.

## Le jeu
Badge RFID, mode au joystick (entraînement / compétition), évaluation sur x départs F1 (5 proposés), puis virage, drapeaux, trajectoire. La Pi calcule niveau, pénalités, score et classement.

## Matériel
Arduino Uno, Raspberry Pi 4, Grove Chainable RGB LED v2.0, OLED 96×96, anneau WS2813 20 LED, joystick, bouton Grove, afficheur 4 chiffres, lecteur RFID 125 kHz, LED rouges, buzzer. Liste susceptible de changer.

## Repères
- Broches : `docs/cablage.md`. Protocole : `docs/protocole_i2c.md` (garder `protocol.h` et `i2c_link.py` identiques).
- Arduino ne compile les sous-dossiers que sous `src/`.
- Timer1 est réservé au chronomètre (capture sur D8) ; le tick FreeRTOS (watchdog, environ 15 ms) ne sert pas à mesurer.
- SoftwareSerial occupe les interruptions PCINT : ne pas en définir d'autres.
- L'OLED est sur la Pi.
- Test Pi sans matériel : `cd raspberry && python3 -m unittest discover -s tests`.
- Rapport : `python3 docs/rapport/build.py` (reportlab, pypdf, graphviz `dot`, police Carlito sous Linux).

## À faire / à confirmer
- Tester sur carte : chronomètre, I2C, format de trame RFID, seuils du joystick.
- Écrire les 3 autres jeux et les pilotes afficheur, anneau, LED RGB, OLED.
- Ajuster notes et seuils (`raspberry/level.py`) ; ce sont des propositions.
- `docs/rapport/description.pdf` parle d'un anneau de 24 LED ; la liste du matériel en donne 20.

Les TD (séances 1 et 2) sont dans un autre dépôt : https://github.com/MariusBbd1/RTOS_Lessons
