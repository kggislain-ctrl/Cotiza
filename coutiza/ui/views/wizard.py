"""Création d'une tontine en 4 petites étapes : une seule question par écran."""
from datetime import date, datetime, time

import flet as ft

from ...services.tontines import ServiceError
from ...utils import FREQUENCES, parse_int
from .. import theme as th
from ..widgets import base_view, big_button, field, heading, option_card, text, toast

TOTAL = 4


def _etat(app) -> dict:
    if app.wizard is None:
        app.wizard = {"step": 0, "nom": "", "montant": "", "freq": "monthly", "date": date.today()}
    return app.wizard


def _retour(app, w) -> None:
    if w["step"] > 0:
        w["step"] -= 1
        app.refresh()
    else:
        app.wizard = None
        app.back()


def _suivant(app, w) -> None:
    t = app.t
    if w["step"] == 0 and not w["nom"].strip():
        return toast(app, t("err_nom_vide"), error=True)
    if w["step"] == 1 and not parse_int(w["montant"]):
        return toast(app, t("err_montant_invalide"), error=True)
    if w["step"] < TOTAL - 1:
        w["step"] += 1
        return app.refresh()
    try:
        tid = app.svc.creer_tontine(w["nom"], parse_int(w["montant"]), w["freq"], w["date"])
    except ServiceError as ex:
        return toast(app, t(f"err_{ex.code}"), error=True)
    app.wizard = None
    app.go(f"/tontine/{tid}/membres")  # on enchaîne sur l'ajout des membres


def _choisir_date(app, w) -> None:
    def change(e):
        w["date"] = e.control.value.date()
        app.refresh()

    app.page.open(ft.DatePicker(
        value=datetime.combine(w["date"], time()),
        first_date=datetime(2020, 1, 1),
        last_date=datetime(2040, 12, 31),
        on_change=change,
    ))


def build(app) -> ft.View:
    t, w = app.t, _etat(app)
    step = w["step"]
    controls = [
        text(t("wiz_step", n=step + 1, total=TOTAL), size=18),
        ft.ProgressBar(value=(step + 1) / TOTAL, color=th.GREEN, bgcolor=th.LINE, bar_height=10),
    ]
    suite = lambda e: _suivant(app, w)  # noqa: E731

    if step == 0:
        controls += [
            heading(t("wiz_q_nom")),
            text(t("wiz_h_nom")),
            field(t("wiz_f_nom"), w["nom"], words=True, autofocus=True, on_submit=suite,
                  on_change=lambda e: w.__setitem__("nom", e.control.value)),
        ]
    elif step == 1:
        apercu = text("", size=20, color=th.GREEN_DARK, bold=True)

        def saisie(e):
            w["montant"] = e.control.value
            valeur = parse_int(w["montant"])
            apercu.value = t("wiz_preview", montant=t.money(valeur)) if valeur else ""
            apercu.update()

        valeur = parse_int(w["montant"])
        apercu.value = t("wiz_preview", montant=t.money(valeur)) if valeur else ""
        controls += [
            heading(t("wiz_q_montant")),
            text(t("wiz_h_montant")),
            field(t("wiz_f_montant"), w["montant"], keyboard=ft.KeyboardType.NUMBER,
                  autofocus=True, on_change=saisie, on_submit=suite),
            apercu,
        ]
    elif step == 2:
        controls.append(heading(t("wiz_q_freq")))
        for f in FREQUENCES:
            controls.append(option_card(
                t(f"freq_{f}").capitalize(), w["freq"] == f,
                lambda e, f=f: (w.__setitem__("freq", f), app.refresh()),
            ))
    else:
        controls += [
            heading(t("wiz_q_date")),
            big_button(t.date(w["date"]), lambda e: _choisir_date(app, w),
                       icon=ft.Icons.EVENT, kind="secondary", subtitle=t("wiz_pick_date")),
        ]

    libelle = t("wiz_create") if step == TOTAL - 1 else t("continue")
    controls.append(big_button(libelle, suite, icon=ft.Icons.CHECK if step == TOTAL - 1 else None))
    return base_view(app, "/nouvelle", t("wiz_title"), controls, on_back=lambda e: _retour(app, w))
