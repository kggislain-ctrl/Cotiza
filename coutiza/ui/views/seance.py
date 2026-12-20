"""La réunion : un toucher sur un nom = payé / pas payé.

Les lignes sont modifiées sur place (sans reconstruire l'écran) pour que la liste
ne remonte pas en haut à chaque toucher, même avec 40 membres.
"""
import flet as ft

from ...services import whatsapp as wa
from ...services.tontines import ServiceError
from .. import theme as th
from ..widgets import (BOLD, avatar, base_view, big_button, card, confirm, error_view, text, toast)


class _Ligne:
    """Une ligne de la liste : nom, montant dû, état payé / pas payé."""

    def __init__(self, app, tt, seance, p, on_change):
        self.app, self.tt, self.seance, self.p, self.on_change = app, tt, seance, p, on_change
        t = app.t
        self.icone = ft.Icon(size=26)
        self.libelle = ft.Text(size=18, weight=BOLD)
        self.badge = ft.Container(
            content=ft.Row([self.icone, self.libelle], spacing=6, tight=True),
            border_radius=14,
            padding=ft.padding.symmetric(horizontal=12, vertical=10),
        )
        self.rappel = ft.TextButton(
            text=t("s_remind"),
            icon=ft.Icons.CHAT,
            icon_color=th.GREEN,
            style=ft.ButtonStyle(color=th.GREEN, text_style=ft.TextStyle(size=16, weight=BOLD)),
            on_click=self._rappeler,
        )
        details = f"{t.plural('mains', p['mains'])} · {t.money(p['montant_du'])}"
        colonne = [ft.Text(p["nom"], size=21, weight=BOLD, color=th.INK), text(details, size=16)]
        if p["telephone"]:
            colonne.append(self.rappel)
        self.carte = card(
            ft.Row([avatar(p["nom"]), ft.Column(colonne, spacing=2, expand=True), self.badge], spacing=14),
            on_click=self._basculer,
        )
        self.dessiner()

    def dessiner(self) -> None:
        t, paye = self.app.t, bool(self.p["paye"])
        self.badge.bgcolor = th.GREEN_LIGHT if paye else th.RED_LIGHT
        couleur = th.GREEN_DARK if paye else th.RED
        self.icone.name = ft.Icons.CHECK_CIRCLE if paye else ft.Icons.SCHEDULE
        self.icone.color = couleur
        self.libelle.value = t("s_paid") if paye else t("s_unpaid")
        self.libelle.color = couleur
        self.carte.border = ft.border.all(2, th.GREEN) if paye else ft.border.all(1, th.LINE)
        self.rappel.visible = not paye

    def _basculer(self, e) -> None:
        try:
            nouveau = self.app.svc.basculer_paiement(self.seance["id"], self.p["membre_id"])
        except ServiceError as ex:
            return toast(self.app, self.app.t(f"err_{ex.code}"), error=True)
        self.p["paye"] = int(nouveau)
        self.dessiner()
        self.on_change()
        self.app.page.update()

    def _rappeler(self, e) -> None:
        texte = wa.texte_rappel(self.app.t, self.tt, self.seance, self.p)
        self.app.share_whatsapp(texte, self.p["telephone"])


def build(app, tid: int) -> ft.View:
    t, svc = app.t, app.svc
    route = f"/tontine/{tid}/seance"
    tt = svc.get_tontine(tid)
    if tt is None:
        return error_view(app, route, "introuvable")
    try:
        seance = svc.ouvrir_seance(tid)
    except ServiceError as ex:
        return error_view(app, route, ex.code)
    sid = seance["id"]

    barre = ft.ProgressBar(color=th.GREEN, bgcolor=th.LINE, bar_height=14)
    montants = ft.Text(size=22, weight=BOLD, color=th.INK)
    compte = text("", size=18)

    def maj_entete() -> None:
        r = svc.resume_seance(sid)
        barre.value = r["collecte"] / r["attendu"] if r["attendu"] else 0
        montants.value = t("s_collected", collecte=t.money(r["collecte"]), attendu=t.money(r["attendu"]))
        compte.value = t("s_count", payes=r["nb_payes"], total=r["nb_total"])

    maj_entete()
    lignes = [_Ligne(app, tt, seance, p, maj_entete) for p in svc.paiements(sid)]

    def partager(e) -> None:
        texte = wa.texte_point_seance(t, tt, svc.get_seance(sid), svc.resume_seance(sid))
        app.share_whatsapp(texte)

    def terminer(e) -> None:
        n = len(svc.resume_seance(sid)["impayes"])
        message = t("s_finish_all") if n == 0 else t.plural("s_finish_unpaid", n)

        def faire() -> None:
            try:
                svc.cloturer_seance(sid)
            except ServiceError as ex:
                return toast(app, t(f"err_{ex.code}"), error=True)
            toast(app, t("s_done"))
            app.go(f"/tontine/{tid}")

        confirm(app, t("s_finish_title"), message, faire, t("s_finish_yes"))

    entete = card(ft.Column([
        text(t("s_receives"), size=17),
        ft.Row([
            avatar(seance["beneficiaire_nom"] or "?"),
            ft.Text(seance["beneficiaire_nom"] or "—", size=26, weight=BOLD, color=th.GREEN_DARK, expand=True),
        ], spacing=14),
        text(t.date(seance["date_seance"]), size=17),
        barre, montants, compte,
    ], spacing=8))

    controls = [entete, text(t("s_hint"), size=17)] + [ligne.carte for ligne in lignes] + [
        big_button(t("s_share"), partager, icon=ft.Icons.SEND, kind="secondary"),
        big_button(t("s_finish"), terminer, icon=ft.Icons.CHECK_CIRCLE),
    ]
    return base_view(app, route, t("s_title", n=seance["numero"]), controls)
