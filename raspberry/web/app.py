#!/usr/bin/env python3
"""Page du classement : http://<pi>:8000"""
import html
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from db import Database  # noqa: E402

DB = sys.argv[1] if len(sys.argv) > 1 else "f1.db"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        rows = "".join(f"<tr><td>{html.escape(str(n))}</td><td>{l}</td><td>{s:.0f}</td></tr>"
                       for n, l, s in Database(DB).leaderboard())
        body = ("<!doctype html><meta charset='utf-8'><title>Classement F1</title><h1>Classement</h1>"
                f"<table><tr><th>Joueur</th><th>Niveau</th><th>Score</th></tr>{rows}</table>").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("", 8000), Handler).serve_forever()
