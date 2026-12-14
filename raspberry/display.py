"""Affichage sur l'écran OLED 96x96 (branché sur la Pi). Console tant que le pilote manque."""


def show(*lines):
    # TODO : OLED via luma.oled (vérifier le contrôleur du module, SSD1327 attendu)
    print(" | ".join(str(x) for x in lines))
