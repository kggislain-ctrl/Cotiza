"""Liste des membres + fenêtre d'ajout / de modification."""
import flet as ft

from ...services.tontines import ServiceError
from ...utils import parse_int
from .. import theme as th
from ..widgets import (BOLD, avatar, base_view, big_button, card, chip, confirm, error_view, field,
                       heading, text)


def _dialogue(app, tid: int, membre: dict | None = None) -> None:
    t, svc, page = app.t, app.svc, app.page
    nom = field(t("m_name"), membre["nom"] if membre else "", words=True, autofocus=True)
    tel = field(t("m_phone"), membre["telephone"] if membre else "", keyboard=ft.KeyboardType.PHONE,
                hint=t("m_phone_hint"))
    mains = field(t("m_mains"), str(membre["mains"]) if membre else "1", keyboard=ft.KeyboardType.NUMBER)
    erreur = text("", size=17, color=th.RED, bold=True)
    holder = {}

    def fermer(e=None):
        page.close(holder["dlg"])

    def enregistrer(autre: bool):
        def _():
            try:
                if membre:
                    svc.modifier_membre(membre["id"], nom.value, tel.value, parse_int(mains.value))
                else:
                    svc.ajouter_membre(tid, nom.value, tel.value, parse_int(mains.value))
            except ServiceError as ex:
                erreur.value = t(f"err_{ex.code}")
                return holder["dlg"].update()
            fermer()
            app.refresh()
            if autre:
                _dialogue(app, tid)
        return lambda e: _()

    def retirer(e):
        fermer()
        confirm(app, t("m_remove_title", nom=membre["nom"]), t("m_remove_text"),
                lambda: (svc.retirer_membre(membre["id"]), app.refresh()),
                t("m_remove_yes"), danger=True)

    taille = ft.ButtonStyle(text_style=ft.TextStyle(size=18))
    actions = [ft.TextButton(text=t("cancel"), on_click=fermer, style=taille)]
    if membre:
        actions.insert(0, ft.TextButton(text=t("m_remove"), on_click=retirer,
                                        style=ft.ButtonStyle(color=th.RED, text_style=ft.TextStyle(size=18))))
    else:
        actions.append(ft.TextButton(text=t("m_save_another"), on_click=enregistrer(True), style=taille))
    actions.append(ft.FilledButton(text=t("save"), on_click=enregistrer(False),
                                   style=ft.ButtonStyle(bgcolor=th.GREEN, color=th.WHITE,
                                                        text_style=ft.TextStyle(size=18, weight=BOLD))))
    holder["dlg"] = ft.AlertDialog(
        modal=True,
        title=ft.Text(t("m_edit_title") if membre else t("m_new_title"), size=24, weight=BOLD),
        content=ft.Column([nom, tel, mains, erreur], tight=True, spacing=14),
        actions=actions,
        actions_alignment=ft.MainAxisAlignment.END,
        scrollable=True,
    )
    page.open(holder["dlg"])


def _ligne(app, tid: int, m: dict) -> ft.Container:
    t = app.t
    return card(
        ft.Row([
            avatar(m["nom"]),
            ft.Column([
                ft.Text(m["nom"], size=21, weight=BOLD, color=th.INK),
                text(m["telephone"] or "—", size=16),
            ], spacing=2, expand=True),
            chip(t.plural("mains", m["mains"]), "ok" if m["mains"] > 1 else "neutral"),
        ], spacing=14),
        on_click=lambda e: _dialogue(app, tid, m),
    )


def build(app, tid: int) -> ft.View:
    t = app.t
    route = f"/tontine/{tid}/membres"
    if app.svc.get_tontine(tid) is None:
        return error_view(app, route, "introuvable")
    membres = app.svc.lister_membres(tid)
    controls = [
        big_button(t("mem_add"), lambda e: _dialogue(app, tid), icon=ft.Icons.PERSON_ADD),
        heading(t.plural("membres", len(membres))),
    ]
    if membres:
        controls += [_ligne(app, tid, m) for m in membres]
    else:
        controls.append(text(t("mem_empty"), size=20))
    return base_view(app, route, t("mem_title"), controls)
