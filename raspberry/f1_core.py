#!/usr/bin/env python3
"""Boucle de jeu : la Pi (maître) décide, l'Arduino (esclave) exécute."""
import argparse
import time
from statistics import mean

import display
import i2c_link as link
import level
from db import Database
from mqtt import Publisher

# Suite de jeux identique pour tous en compétition
COMPETITION_GAMES = [link.START_F1, link.CORNER, link.FLAGS, link.TRACK]
TRAINING_ROUNDS = 4


def play(arduino, game, lvl):
    dmin, dmax, limit = level.SETTINGS[game][lvl]
    return arduino.play(game, lvl, dmin, dmax, limit)


def run_game(arduino, db, publisher, pause=1.0):
    badge, mode = arduino.player()
    game_id = db.new_game(badge, mode)
    publisher.publish("f1/etat", "en jeu", retain=True)

    # 1. Évaluation
    results = []
    for _ in range(level.EVAL_ROUNDS):
        r = play(arduino, link.START_F1, 1)
        results.append(r)
        db.add_round(game_id, 1, r, level.game_score(r))
        arduino.show(r.time_ms, sound=1)
        time.sleep(pause)
    score = level.evaluate(results)
    lvl = level.level_of(score)
    scores = [score]
    display.show("Evaluation", f"note {score:.0f}", f"niveau {lvl}")

    # 2. Jeux suivants
    available = list(COMPETITION_GAMES)
    rounds = list(COMPETITION_GAMES) if mode == link.COMPETITION else [None] * TRAINING_ROUNDS
    for game in rounds:
        game = game or db.weakest_game(badge, available)
        r = play(arduino, game, lvl)
        if r.flags & link.NOT_IMPLEMENTED:
            if game in available:
                available.remove(game)
            continue
        note = level.game_score(r)
        scores.append(note)
        db.add_round(game_id, lvl, r, note)
        arduino.show(r.time_ms, sound=1)
        display.show(f"jeu {game}", f"note {note:.0f}")
        if mode == link.TRAINING:
            lvl = level.next_level(lvl, note)
        time.sleep(pause)

    # 3. Fin
    final = mean(scores)
    db.finish(game_id, badge, lvl, final)
    publisher.publish(f"f1/joueur/{badge}/resultat", {"mode": mode, "niveau": lvl, "score": round(final, 1)})
    publisher.publish("f1/classement", db.leaderboard(), retain=True)
    display.show("Fin", f"score {final:.0f}", f"niveau {lvl}")
    publisher.publish("f1/etat", "libre", retain=True)
    arduino.reset()
    return final


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sim", action="store_true", help="Arduino simulé, une seule partie")
    ap.add_argument("--db", default="f1.db")
    args = ap.parse_args()

    if args.sim:
        from fake_arduino import FakeBus
        run_game(link.Arduino(FakeBus()), Database(":memory:"), Publisher(enabled=False), pause=0)
        return

    arduino, db, publisher = link.Arduino(link.SMBus()), Database(args.db), Publisher()
    while True:
        try:
            state, _ = arduino.status()
            if state == link.ST_READY:
                run_game(arduino, db, publisher)
        except (OSError, TimeoutError) as e:
            print(f"Erreur de liaison : {e}")
            try:
                arduino.reset()
            except OSError:
                pass
            time.sleep(1)
        time.sleep(0.1)


if __name__ == "__main__":
    main()
