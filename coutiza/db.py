"""Accès SQLite : connexion, migrations, petites aides de requête."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

MIGRATIONS = [
    # --- version 1 -------------------------------------------------------
    """
    CREATE TABLE reglages (
        cle    TEXT PRIMARY KEY,
        valeur TEXT NOT NULL
    );

    CREATE TABLE tontines (
        id           INTEGER PRIMARY KEY AUTOINCREMENT,
        nom          TEXT    NOT NULL,
        montant_main INTEGER NOT NULL CHECK (montant_main > 0),
        frequence    TEXT    NOT NULL CHECK (frequence IN ('weekly','biweekly','monthly')),
        date_debut   TEXT    NOT NULL,
        cycle        INTEGER NOT NULL DEFAULT 1,
        cree_le      TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE membres (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        tontine_id INTEGER NOT NULL REFERENCES tontines(id) ON DELETE CASCADE,
        nom        TEXT    NOT NULL,
        telephone  TEXT    NOT NULL DEFAULT '',
        mains      INTEGER NOT NULL DEFAULT 1 CHECK (mains BETWEEN 1 AND 20),
        actif      INTEGER NOT NULL DEFAULT 1
    );

    -- Une ligne par « main » : c'est l'ordre de passage du cycle en cours.
    CREATE TABLE ordre (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        tontine_id INTEGER NOT NULL REFERENCES tontines(id) ON DELETE CASCADE,
        membre_id  INTEGER NOT NULL REFERENCES membres(id)  ON DELETE CASCADE,
        position   INTEGER NOT NULL,
        recu       INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE seances (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        tontine_id      INTEGER NOT NULL REFERENCES tontines(id) ON DELETE CASCADE,
        numero          INTEGER NOT NULL,
        date_seance     TEXT    NOT NULL,
        beneficiaire_id INTEGER REFERENCES membres(id) ON DELETE SET NULL,
        cloturee        INTEGER NOT NULL DEFAULT 0,
        UNIQUE (tontine_id, numero)
    );

    CREATE TABLE paiements (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        seance_id  INTEGER NOT NULL REFERENCES seances(id) ON DELETE CASCADE,
        membre_id  INTEGER NOT NULL REFERENCES membres(id) ON DELETE CASCADE,
        montant_du INTEGER NOT NULL,
        paye       INTEGER NOT NULL DEFAULT 0,
        UNIQUE (seance_id, membre_id)
    );

    CREATE INDEX idx_membres_tontine ON membres(tontine_id);
    CREATE INDEX idx_ordre_tontine   ON ordre(tontine_id, position);
    CREATE INDEX idx_seances_tontine ON seances(tontine_id, numero);
    """,
]


class Database:
    def __init__(self, path: str | Path = ":memory:") -> None:
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._migrate()

    def _migrate(self) -> None:
        version = self.conn.execute("PRAGMA user_version").fetchone()[0]
        for numero, script in enumerate(MIGRATIONS[version:], start=version + 1):
            self.conn.executescript(script)
            self.conn.execute(f"PRAGMA user_version = {numero}")
            self.conn.commit()

    @contextmanager
    def tx(self) -> Iterator[sqlite3.Connection]:
        """Transaction : tout réussit, ou rien n'est enregistré."""
        try:
            yield self.conn
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        with self.tx() as c:
            return c.execute(sql, params)

    def query(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def one(self, sql: str, params: tuple = ()) -> dict[str, Any] | None:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row else None

    def close(self) -> None:
        self.conn.close()
