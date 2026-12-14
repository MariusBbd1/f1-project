"""Calcul des notes, des niveaux et réglages de chaque jeu (valeurs à ajuster par des essais)."""
from statistics import mean, pstdev

from i2c_link import CORNER, FALSE_START, FLAGS, START_F1, TIMEOUT, TRACK

EVAL_ROUNDS = 5
ANTICIPATION_MS = 100  # en dessous, réaction impossible pour un humain

# Réglages par niveau : délais en x100 ms, limite en x10 ms
SETTINGS = {
    START_F1: {1: (10, 20, 200), 2: (8, 30, 200), 3: (5, 40, 200)},
    CORNER:   {1: (10, 20, 150), 2: (8, 25, 120), 3: (5, 30, 80)},
    FLAGS:    {1: (10, 20, 100), 2: (8, 25, 80),  3: (5, 30, 50)},
    TRACK:    {1: (10, 10, 400), 2: (10, 10, 300), 3: (10, 10, 200)},
}


def clamp(x):
    return max(0.0, min(100.0, x))


def is_false_start(r):
    return bool(r.flags & FALSE_START) or (not r.flags & TIMEOUT and r.time_ms < ANTICIPATION_MS)


def start_score(time_ms):
    return clamp(100 * (500 - time_ms) / 350)


def evaluate(results):
    """Note d'évaluation sur 100 : 80 % vitesse, 20 % régularité."""
    times = [r.time_ms for r in results if not r.flags & TIMEOUT and not is_false_start(r)]
    if not times:
        return 0.0
    penalty = 20 * sum(is_false_start(r) for r in results)
    speed = start_score(mean(times))
    regularity = clamp(100 - pstdev(times))
    return clamp(0.8 * speed + 0.2 * regularity - penalty)


def game_score(r):
    if r.game == START_F1:
        if is_false_start(r) or r.flags & TIMEOUT:
            return 0.0
        return start_score(r.time_ms)
    return clamp(r.precision)


def level_of(score):
    return 1 if score < 40 else 2 if score < 70 else 3


def next_level(level, score):
    """Entraînement : plus dur à partir de 70, plus facile sous 40."""
    if score >= 70:
        return min(3, level + 1)
    if score < 40:
        return max(1, level - 1)
    return level
