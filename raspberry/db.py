"""Historique des joueurs (SQLite)."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS joueur (id_badge TEXT PRIMARY KEY, pseudo TEXT, niveau INTEGER);
CREATE TABLE IF NOT EXISTS partie (id INTEGER PRIMARY KEY, id_badge TEXT NOT NULL REFERENCES joueur,
    mode INTEGER NOT NULL, date TEXT DEFAULT CURRENT_TIMESTAMP, score_final REAL);
CREATE TABLE IF NOT EXISTS manche (id INTEGER PRIMARY KEY, id_partie INTEGER NOT NULL REFERENCES partie,
    jeu INTEGER, niveau INTEGER, temps_ms INTEGER, erreurs INTEGER, note REAL);
"""


class Database:
    def __init__(self, path="f1.db"):
        self.con = sqlite3.connect(path)
        self.con.executescript(SCHEMA)

    def new_game(self, badge, mode):
        with self.con:
            self.con.execute("INSERT OR IGNORE INTO joueur (id_badge) VALUES (?)", (badge,))
            return self.con.execute("INSERT INTO partie (id_badge, mode) VALUES (?, ?)", (badge, mode)).lastrowid

    def add_round(self, game_id, level, r, score):
        with self.con:
            self.con.execute("INSERT INTO manche (id_partie, jeu, niveau, temps_ms, erreurs, note) "
                             "VALUES (?, ?, ?, ?, ?, ?)", (game_id, r.game, level, r.time_ms, r.errors, score))

    def finish(self, game_id, badge, level, score):
        with self.con:
            self.con.execute("UPDATE partie SET score_final = ? WHERE id = ?", (score, game_id))
            self.con.execute("UPDATE joueur SET niveau = ? WHERE id_badge = ?", (level, badge))

    def weakest_game(self, badge, games):
        """Jeu à la plus faible note moyenne ; un jeu jamais joué passe en premier."""
        rows = dict(self.con.execute(
            "SELECT jeu, AVG(note) FROM manche JOIN partie ON partie.id = id_partie "
            "WHERE id_badge = ? GROUP BY jeu", (badge,)))
        return min(games, key=lambda g: rows.get(g, -1))

    def leaderboard(self, limit=10):
        return self.con.execute(
            "SELECT COALESCE(pseudo, joueur.id_badge), niveau, MAX(score_final) AS s FROM partie "
            "JOIN joueur USING (id_badge) WHERE mode = 1 AND score_final IS NOT NULL "
            "GROUP BY joueur.id_badge ORDER BY niveau DESC, s DESC LIMIT ?", (limit,)).fetchall()
