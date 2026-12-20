"""Logique métier de Coutiza : tontines, membres, ordre de passage, réunions.

Aucune dépendance à l'interface : tout ce fichier est testable seul.

Vocabulaire
-----------
- main      : une part de la tontine. Un membre peut en avoir plusieurs.
- ordre     : une ligne par main, dans l'ordre où elles reçoivent (cycle en cours).
- cycle     : un tour complet, jusqu'à ce que chaque main ait reçu une fois.
- réunion   : une séance de cotisation ; son bénéficiaire est la prochaine main de l'ordre.
"""
from __future__ import annotations

import random
from datetime import date
from typing import Any

from ..db import Database
from ..utils import FREQUENCES, date_seance

Row = dict[str, Any]


class ServiceError(Exception):
    """Erreur métier. `code` correspond à la clé de traduction « err_<code> »."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class TontineService:
    def __init__(self, db: Database) -> None:
        self.db = db

    # ------------------------------------------------------------------ réglages
    def get_setting(self, cle: str, default: str | None = None) -> str | None:
        row = self.db.one("SELECT valeur FROM reglages WHERE cle = ?", (cle,))
        return row["valeur"] if row else default

    def set_setting(self, cle: str, valeur: str) -> None:
        self.db.execute(
            "INSERT INTO reglages(cle, valeur) VALUES (?, ?) "
            "ON CONFLICT(cle) DO UPDATE SET valeur = excluded.valeur",
            (cle, valeur),
        )

    # ------------------------------------------------------------------ tontines
    _SELECT_TONTINE = (
        "SELECT t.*, (SELECT COUNT(*) FROM membres m "
        "WHERE m.tontine_id = t.id AND m.actif = 1) AS nb_membres FROM tontines t"
    )

    @staticmethod
    def _tontine(row: Row | None) -> Row | None:
        if row is not None:
            row["date_debut"] = date.fromisoformat(row["date_debut"])
        return row

    def creer_tontine(self, nom: str, montant_main: int | None, frequence: str, date_debut: date) -> int:
        nom = (nom or "").strip()
        if not nom:
            raise ServiceError("nom_vide")
        if not montant_main or montant_main <= 0:
            raise ServiceError("montant_invalide")
        if frequence not in FREQUENCES:
            raise ServiceError("frequence_invalide")
        cur = self.db.execute(
            "INSERT INTO tontines(nom, montant_main, frequence, date_debut) VALUES (?, ?, ?, ?)",
            (nom, montant_main, frequence, date_debut.isoformat()),
        )
        return int(cur.lastrowid)

    def lister_tontines(self) -> list[Row]:
        rows = self.db.query(self._SELECT_TONTINE + " ORDER BY t.id DESC")
        return [self._tontine(r) for r in rows]

    def get_tontine(self, tid: int) -> Row | None:
        return self._tontine(self.db.one(self._SELECT_TONTINE + " WHERE t.id = ?", (tid,)))

    def supprimer_tontine(self, tid: int) -> None:
        self.db.execute("DELETE FROM tontines WHERE id = ?", (tid,))

    # ------------------------------------------------------------------ membres
    @staticmethod
    def _valider_mains(mains: int | None) -> int:
        if mains is None or not 1 <= int(mains) <= 20:
            raise ServiceError("mains_invalide")
        return int(mains)

    def lister_membres(self, tid: int) -> list[Row]:
        return self.db.query(
            "SELECT * FROM membres WHERE tontine_id = ? AND actif = 1 ORDER BY nom COLLATE NOCASE",
            (tid,),
        )

    def get_membre(self, mid: int) -> Row | None:
        return self.db.one("SELECT * FROM membres WHERE id = ?", (mid,))

    def ajouter_membre(self, tid: int, nom: str, telephone: str = "", mains: int | None = 1) -> int:
        nom = (nom or "").strip()
        if not nom:
            raise ServiceError("nom_vide")
        mains = self._valider_mains(mains)
        with self.db.tx() as c:
            cur = c.execute(
                "INSERT INTO membres(tontine_id, nom, telephone, mains) VALUES (?, ?, ?, ?)",
                (tid, nom, (telephone or "").strip(), mains),
            )
            mid = int(cur.lastrowid)
            self._synchroniser_membre(c, tid, mid)
        return mid

    def modifier_membre(self, mid: int, nom: str, telephone: str, mains: int | None) -> None:
        nom = (nom or "").strip()
        if not nom:
            raise ServiceError("nom_vide")
        mains = self._valider_mains(mains)
        membre = self.get_membre(mid)
        if membre is None:
            raise ServiceError("introuvable")
        with self.db.tx() as c:
            c.execute(
                "UPDATE membres SET nom = ?, telephone = ?, mains = ? WHERE id = ?",
                (nom, (telephone or "").strip(), mains, mid),
            )
            self._synchroniser_membre(c, membre["tontine_id"], mid)

    def retirer_membre(self, mid: int) -> None:
        """Retire le membre de la tontine. Son historique (réunions passées) est conservé."""
        membre = self.get_membre(mid)
        if membre is None:
            return
        with self.db.tx() as c:
            c.execute("UPDATE membres SET actif = 0 WHERE id = ?", (mid,))
            self._synchroniser_membre(c, membre["tontine_id"], mid)

    # ----- synchronisation interne : garde ordre de passage et réunion ouverte cohérents
    @staticmethod
    def _renumeroter(c, tid: int) -> None:
        ids = c.execute(
            "SELECT id FROM ordre WHERE tontine_id = ? ORDER BY position, id", (tid,)
        ).fetchall()
        for i, r in enumerate(ids, start=1):
            c.execute("UPDATE ordre SET position = ? WHERE id = ?", (i, r["id"]))

    @staticmethod
    def _maj_beneficiaire(c, tid: int) -> None:
        ouverte = c.execute(
            "SELECT id FROM seances WHERE tontine_id = ? AND cloturee = 0", (tid,)
        ).fetchone()
        if ouverte:
            nxt = c.execute(
                "SELECT membre_id FROM ordre WHERE tontine_id = ? AND recu = 0 "
                "ORDER BY position LIMIT 1", (tid,)
            ).fetchone()
            c.execute(
                "UPDATE seances SET beneficiaire_id = ? WHERE id = ?",
                (nxt["membre_id"] if nxt else None, ouverte["id"]),
            )

    def _synchroniser_membre(self, c, tid: int, mid: int) -> None:
        membre = c.execute("SELECT mains, actif FROM membres WHERE id = ?", (mid,)).fetchone()
        tontine = c.execute("SELECT montant_main FROM tontines WHERE id = ?", (tid,)).fetchone()
        cible = membre["mains"] if membre["actif"] else 0

        # 1) ordre de passage
        cycle_en_cours = c.execute(
            "SELECT 1 FROM ordre WHERE tontine_id = ? AND recu = 0 LIMIT 1", (tid,)
        ).fetchone()
        slots = c.execute(
            "SELECT id, recu FROM ordre WHERE tontine_id = ? AND membre_id = ? ORDER BY position",
            (tid, mid),
        ).fetchall()
        if len(slots) < cible and cycle_en_cours:
            pos = c.execute(
                "SELECT COALESCE(MAX(position), 0) AS p FROM ordre WHERE tontine_id = ?", (tid,)
            ).fetchone()["p"]
            for _ in range(cible - len(slots)):
                pos += 1
                c.execute(
                    "INSERT INTO ordre(tontine_id, membre_id, position) VALUES (?, ?, ?)",
                    (tid, mid, pos),
                )
        elif len(slots) > cible:
            exces = len(slots) - cible
            for s in reversed(slots):
                if exces == 0:
                    break
                if not s["recu"]:  # une main déjà passée n'est jamais effacée
                    c.execute("DELETE FROM ordre WHERE id = ?", (s["id"],))
                    exces -= 1
        self._renumeroter(c, tid)

        # 2) réunion ouverte : montant dû à jour
        ouverte = c.execute(
            "SELECT id FROM seances WHERE tontine_id = ? AND cloturee = 0", (tid,)
        ).fetchone()
        if ouverte:
            if membre["actif"]:
                c.execute(
                    "INSERT INTO paiements(seance_id, membre_id, montant_du) VALUES (?, ?, ?) "
                    "ON CONFLICT(seance_id, membre_id) DO UPDATE SET montant_du = excluded.montant_du "
                    "WHERE paiements.paye = 0",
                    (ouverte["id"], mid, membre["mains"] * tontine["montant_main"]),
                )
            else:
                c.execute(
                    "DELETE FROM paiements WHERE seance_id = ? AND membre_id = ? AND paye = 0",
                    (ouverte["id"], mid),
                )
        self._maj_beneficiaire(c, tid)

    # ------------------------------------------------------------------ ordre de passage
    def _tirer(self, c, tid: int) -> None:
        if c.execute("SELECT 1 FROM ordre WHERE tontine_id = ? AND recu = 1 LIMIT 1", (tid,)).fetchone():
            raise ServiceError("tirage_impossible")
        membres = c.execute(
            "SELECT id, mains FROM membres WHERE tontine_id = ? AND actif = 1 ORDER BY id", (tid,)
        ).fetchall()
        if not membres:
            raise ServiceError("aucun_membre")
        slots = [m["id"] for m in membres for _ in range(m["mains"])]
        random.SystemRandom().shuffle(slots)
        c.execute("DELETE FROM ordre WHERE tontine_id = ?", (tid,))
        for pos, mid in enumerate(slots, start=1):
            c.execute(
                "INSERT INTO ordre(tontine_id, membre_id, position) VALUES (?, ?, ?)", (tid, mid, pos)
            )
        self._maj_beneficiaire(c, tid)

    def tirer_au_sort(self, tid: int) -> None:
        with self.db.tx() as c:
            self._tirer(c, tid)

    def nouveau_cycle(self, tid: int) -> None:
        if not self.cycle_termine(tid):
            raise ServiceError("cycle_en_cours")
        with self.db.tx() as c:
            c.execute("UPDATE tontines SET cycle = cycle + 1 WHERE id = ?", (tid,))
            c.execute("DELETE FROM ordre WHERE tontine_id = ?", (tid,))
            self._tirer(c, tid)

    def ordre(self, tid: int) -> list[Row]:
        return self.db.query(
            "SELECT o.id, o.position, o.membre_id, o.recu, m.nom "
            "FROM ordre o JOIN membres m ON m.id = o.membre_id "
            "WHERE o.tontine_id = ? ORDER BY o.position",
            (tid,),
        )

    def ordre_avec_dates(self, tid: int) -> list[Row]:
        """Ordre de passage + numéro et date prévus pour les mains qui n'ont pas encore reçu."""
        tontine = self.get_tontine(tid)
        rows = self.ordre(tid)
        clotures = self.db.one(
            "SELECT COUNT(*) AS n FROM seances WHERE tontine_id = ? AND cloturee = 1", (tid,)
        )["n"]
        rang = 0
        for r in rows:
            if r["recu"]:
                r["numero_prevu"], r["date_prevue"] = None, None
            else:
                rang += 1
                r["numero_prevu"] = clotures + rang
                r["date_prevue"] = date_seance(
                    tontine["date_debut"], tontine["frequence"], clotures + rang
                )
        return rows

    def deplacer(self, slot_id: int, delta: int) -> None:
        """Monte (delta=-1) ou descend (delta=+1) une main qui n'a pas encore reçu."""
        slot = self.db.one("SELECT * FROM ordre WHERE id = ?", (slot_id,))
        if slot is None:
            raise ServiceError("introuvable")
        if slot["recu"]:
            raise ServiceError("deja_recu")
        op, tri = ("<", "DESC") if delta < 0 else (">", "ASC")
        voisin = self.db.one(
            f"SELECT * FROM ordre WHERE tontine_id = ? AND recu = 0 AND position {op} ? "
            f"ORDER BY position {tri} LIMIT 1",
            (slot["tontine_id"], slot["position"]),
        )
        if voisin is None:
            return
        with self.db.tx() as c:
            c.execute("UPDATE ordre SET position = ? WHERE id = ?", (voisin["position"], slot["id"]))
            c.execute("UPDATE ordre SET position = ? WHERE id = ?", (slot["position"], voisin["id"]))
            self._maj_beneficiaire(c, slot["tontine_id"])

    def cycle_termine(self, tid: int) -> bool:
        r = self.db.one(
            "SELECT COUNT(*) AS n, COALESCE(SUM(recu = 0), 0) AS restants FROM ordre WHERE tontine_id = ?",
            (tid,),
        )
        return r["n"] > 0 and r["restants"] == 0

    def prochaine_action(self, tid: int) -> str:
        """Ce que la trésorière doit faire maintenant : guide l'écran d'accueil de la tontine."""
        tontine = self.get_tontine(tid)
        if tontine["nb_membres"] == 0:
            return "ajouter_membres"
        if not self.ordre(tid):
            return "tirage"
        if self.cycle_termine(tid):
            return "nouveau_cycle"
        return "reunion"

    def apercu_prochaine(self, tid: int) -> Row | None:
        for r in self.ordre_avec_dates(tid):
            if not r["recu"]:
                return {"numero": r["numero_prevu"], "date": r["date_prevue"], "beneficiaire_nom": r["nom"]}
        return None

    # ------------------------------------------------------------------ réunions
    def get_seance(self, sid: int) -> Row | None:
        s = self.db.one(
            "SELECT s.*, m.nom AS beneficiaire_nom FROM seances s "
            "LEFT JOIN membres m ON m.id = s.beneficiaire_id WHERE s.id = ?",
            (sid,),
        )
        if s:
            s["date_seance"] = date.fromisoformat(s["date_seance"])
        return s

    def ouvrir_seance(self, tid: int) -> Row:
        """Renvoie la réunion en cours ; la crée si besoin (avec une ligne de paiement par membre)."""
        tontine = self.get_tontine(tid)
        if tontine is None:
            raise ServiceError("introuvable")
        with self.db.tx() as c:
            ouverte = c.execute(
                "SELECT id FROM seances WHERE tontine_id = ? AND cloturee = 0", (tid,)
            ).fetchone()
            if ouverte:
                sid = ouverte["id"]
            else:
                stats = c.execute(
                    "SELECT COUNT(*) AS n, COALESCE(SUM(recu = 0), 0) AS restants "
                    "FROM ordre WHERE tontine_id = ?", (tid,)
                ).fetchone()
                if stats["n"] == 0:
                    raise ServiceError("pas_d_ordre")
                if stats["restants"] == 0:
                    raise ServiceError("cycle_termine")
                numero = c.execute(
                    "SELECT COALESCE(MAX(numero), 0) + 1 AS n FROM seances WHERE tontine_id = ?", (tid,)
                ).fetchone()["n"]
                nxt = c.execute(
                    "SELECT membre_id FROM ordre WHERE tontine_id = ? AND recu = 0 "
                    "ORDER BY position LIMIT 1", (tid,)
                ).fetchone()
                jour = date_seance(tontine["date_debut"], tontine["frequence"], numero)
                sid = c.execute(
                    "INSERT INTO seances(tontine_id, numero, date_seance, beneficiaire_id) VALUES (?, ?, ?, ?)",
                    (tid, numero, jour.isoformat(), nxt["membre_id"]),
                ).lastrowid
                for m in c.execute(
                    "SELECT id, mains FROM membres WHERE tontine_id = ? AND actif = 1", (tid,)
                ).fetchall():
                    c.execute(
                        "INSERT INTO paiements(seance_id, membre_id, montant_du) VALUES (?, ?, ?)",
                        (sid, m["id"], m["mains"] * tontine["montant_main"]),
                    )
        return self.get_seance(sid)

    def paiements(self, sid: int) -> list[Row]:
        return self.db.query(
            "SELECT p.membre_id, p.montant_du, p.paye, m.nom, m.telephone, m.mains "
            "FROM paiements p JOIN membres m ON m.id = p.membre_id "
            "WHERE p.seance_id = ? ORDER BY m.nom COLLATE NOCASE",
            (sid,),
        )

    def basculer_paiement(self, sid: int, mid: int) -> bool:
        """Payé <-> pas payé. Renvoie le nouvel état."""
        seance = self.get_seance(sid)
        if seance is None or seance["cloturee"]:
            raise ServiceError("seance_cloturee")
        actuel = self.db.one(
            "SELECT paye FROM paiements WHERE seance_id = ? AND membre_id = ?", (sid, mid)
        )
        if actuel is None:
            raise ServiceError("introuvable")
        nouveau = 0 if actuel["paye"] else 1
        self.db.execute(
            "UPDATE paiements SET paye = ? WHERE seance_id = ? AND membre_id = ?", (nouveau, sid, mid)
        )
        return bool(nouveau)

    def resume_seance(self, sid: int) -> Row:
        rows = self.paiements(sid)
        payes = [r for r in rows if r["paye"]]
        return {
            "attendu": sum(r["montant_du"] for r in rows),
            "collecte": sum(r["montant_du"] for r in payes),
            "nb_total": len(rows),
            "nb_payes": len(payes),
            "payes": payes,
            "impayes": [r for r in rows if not r["paye"]],
        }

    def cloturer_seance(self, sid: int) -> None:
        with self.db.tx() as c:
            s = c.execute("SELECT tontine_id, cloturee FROM seances WHERE id = ?", (sid,)).fetchone()
            if s is None or s["cloturee"]:
                raise ServiceError("seance_cloturee")
            slot = c.execute(
                "SELECT id FROM ordre WHERE tontine_id = ? AND recu = 0 ORDER BY position LIMIT 1",
                (s["tontine_id"],),
            ).fetchone()
            if slot:
                c.execute("UPDATE ordre SET recu = 1 WHERE id = ?", (slot["id"],))
            c.execute("UPDATE seances SET cloturee = 1 WHERE id = ?", (sid,))

    def historique(self, tid: int) -> list[Row]:
        rows = self.db.query(
            "SELECT s.id, s.numero, s.date_seance, m.nom AS beneficiaire_nom, "
            "COALESCE((SELECT SUM(p.montant_du) FROM paiements p "
            "          WHERE p.seance_id = s.id AND p.paye = 1), 0) AS cagnotte "
            "FROM seances s LEFT JOIN membres m ON m.id = s.beneficiaire_id "
            "WHERE s.tontine_id = ? AND s.cloturee = 1 ORDER BY s.numero DESC",
            (tid,),
        )
        for r in rows:
            r["date_seance"] = date.fromisoformat(r["date_seance"])
        return rows
