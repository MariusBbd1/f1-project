# F1 Reaction Challenge

Jeu de réflexes inspiré des départs de Formule 1. La **Raspberry Pi 4** (maître I2C) estime le niveau du joueur et choisit les jeux ; l'**Arduino Uno** (esclave, FreeRTOS) les exécute et chronomètre.

```
arduino/f1_slave/   croquis Arduino (protocole, communication, pilotes, jeux)
raspberry/          application de la passerelle, page web, services, tests
docs/               câblage, protocole, rapport
```

## État
| Élément | État |
|---|---|
| Protocole I2C, machine à états | écrit, non testé sur carte |
| Départ F1 (LED, bouton, Timer1) | écrit, non testé sur carte |
| Badge RFID, joystick | écrit, format et seuils à vérifier |
| Virage, drapeaux, trajectoire | à écrire |
| Afficheur, anneau, LED RGB, OLED | à écrire (buzzer seul actif) |
| Niveau, base, MQTT, classement | testé en simulation (MQTT et page web non testés) |

## Essayer sans matériel
```sh
cd raspberry
python3 f1_core.py --sim
python3 -m unittest discover -s tests
```

## Arduino
1. Installer la bibliothèque **FreeRTOS** (feilipu, « Arduino_FreeRTOS_Library ») depuis le gestionnaire de bibliothèques.
2. Ouvrir `arduino/f1_slave/f1_slave.ino`, carte « Arduino Uno », puis téléverser.

La mémoire est juste : environ 730 octets de SRAM statique sur 2048, avant les piles des tâches.

## Raspberry Pi
Activer l'I2C (`sudo raspi-config`), câbler selon [docs/cablage.md](docs/cablage.md), puis :
```sh
sudo apt install mosquitto
cd raspberry
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python f1_core.py          # jeu
python web/app.py f1.db    # classement sur le port 8000
```
Les services `systemd/` supposent l'utilisateur `pi` et le dépôt dans `/home/pi/f1-project`.
