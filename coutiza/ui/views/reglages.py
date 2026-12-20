"""Choix de la langue."""
import flet as ft

from ...config import SUPPORTED_LANGS, VERSION
from ...i18n import LANG_NAMES
from ..widgets import base_view, heading, option_card, text


def build(app) -> ft.View:
    t = app.t
    controls = [heading(t("set_choose"))]
    controls += [option_card(LANG_NAMES[code], app.t.lang == code, lambda e, c=code: app.set_lang(c))
                 for code in SUPPORTED_LANGS]
    controls += [text(t("set_note")), text(t("set_version", v=VERSION), size=16)]
    return base_view(app, "/reglages", t("set_title"), controls)
