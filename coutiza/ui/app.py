"""Contrôleur de l'application : navigation, langue, partage WhatsApp."""
from __future__ import annotations

import re

import flet as ft

from ..config import DEFAULT_LANG, SUPPORTED_LANGS
from ..i18n import Translator
from ..services.tontines import TontineService
from ..services.whatsapp import whatsapp_url
from . import theme
from .views import historique, home, membres, ordre, reglages, seance, tontine, wizard

_TONTINE_ROUTE = re.compile(r"^/tontine/(\d+)(?:/(\w+))?$")
_SOUS_ECRANS = {
    None: tontine.build,
    "membres": membres.build,
    "seance": seance.build,
    "ordre": ordre.build,
    "historique": historique.build,
}


class App:
    def __init__(self, page: ft.Page, svc: TontineService) -> None:
        self.page = page
        self.svc = svc
        self.wizard: dict | None = None  # brouillon de la tontine en cours de création
        self.t = Translator(svc.get_setting("lang", DEFAULT_LANG))
        theme.apply(page)
        page.on_route_change = self._on_route_change
        page.on_view_pop = self._on_view_pop

    # ---------------------------------------------------------------- navigation
    def start(self) -> None:
        self.page.go(self.page.route or "/")

    def go(self, route: str) -> None:
        self.page.go(route)

    def back(self) -> None:
        self._on_view_pop(None)

    def refresh(self) -> None:
        """Reconstruit l'écran affiché (après une modification des données)."""
        top = self.page.views[-1]
        self.page.views[-1] = self._make_view(top.route)
        self.page.update()

    @staticmethod
    def _stack(route: str) -> list[str]:
        """« /tontine/3/seance » -> ['/', '/tontine/3', '/tontine/3/seance'] : le bouton Retour marche partout."""
        if route == "/":
            return ["/"]
        m = _TONTINE_ROUTE.match(route)
        if m and m.group(2):
            return ["/", f"/tontine/{m.group(1)}", route]
        return ["/", route]

    def _make_view(self, route: str) -> ft.View:
        if route == "/nouvelle":
            return wizard.build(self)
        if route == "/reglages":
            return reglages.build(self)
        m = _TONTINE_ROUTE.match(route)
        if m and m.group(2) in _SOUS_ECRANS:
            return _SOUS_ECRANS[m.group(2)](self, int(m.group(1)))
        return home.build(self)

    def _on_route_change(self, e) -> None:
        self.page.views.clear()
        for route in self._stack(self.page.route or "/"):
            self.page.views.append(self._make_view(route))
        self.page.update()

    def _on_view_pop(self, e) -> None:
        if len(self.page.views) > 1:
            self.page.views.pop()
            self.page.go(self.page.views[-1].route)

    # ---------------------------------------------------------------- langue
    def set_lang(self, lang: str) -> None:
        if lang in SUPPORTED_LANGS:
            self.svc.set_setting("lang", lang)
            self.t = Translator(lang)
            self.refresh()

    # ---------------------------------------------------------------- WhatsApp
    def share_whatsapp(self, texte: str, telephone: str | None = None) -> None:
        """Ouvre WhatsApp avec le message prêt ; le texte est aussi copié, au cas où."""
        try:
            self.page.set_clipboard(texte)
        except Exception:  # pas bloquant
            pass
        self.page.launch_url(whatsapp_url(texte, telephone))
