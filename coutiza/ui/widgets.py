"""Composants réutilisables. Règles : icône + mot, texte ≥ 18, boutons ≥ 64 px de haut."""
from __future__ import annotations

import flet as ft

from ..utils import initials
from . import theme as th

BOLD = ft.FontWeight.BOLD

# kind -> (fond, texte, bordure)
_BUTTONS = {
    "primary": (th.GREEN, th.WHITE, None),
    "secondary": (th.WHITE, th.GREEN, th.GREEN),
    "danger": (th.WHITE, th.RED, th.RED),
    "ghost": (th.BG, th.MUTED, th.LINE),
}
# kind -> (fond, texte)
_CHIPS = {
    "ok": (th.GREEN_LIGHT, th.GREEN_DARK),
    "warn": (th.OCHRE_LIGHT, th.OCHRE_DARK),
    "late": (th.RED_LIGHT, th.RED),
    "neutral": (th.NEUTRAL_LIGHT, th.MUTED),
}


def heading(value: str) -> ft.Text:
    return ft.Text(value, size=28, weight=BOLD, color=th.INK)


def text(value: str, size: int = 18, color: str = th.MUTED, bold: bool = False) -> ft.Text:
    return ft.Text(value, size=size, color=color, weight=BOLD if bold else None)


def big_button(label, on_click, icon=None, kind="primary", subtitle=None) -> ft.Container:
    bg, fg, border = _BUTTONS[kind]
    lignes = [ft.Text(label, size=22, weight=BOLD, color=fg)]
    if subtitle:
        lignes.append(ft.Text(subtitle, size=16, color=fg))
    contenu = []
    if icon:
        contenu.append(ft.Icon(icon, size=32, color=fg))
    contenu.append(ft.Column(lignes, spacing=2, expand=True))
    return ft.Container(
        content=ft.Row(contenu, spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=bg,
        border=ft.border.all(2, border) if border else None,
        border_radius=16,
        padding=ft.padding.symmetric(horizontal=20, vertical=16),
        on_click=on_click,
        ink=True,
    )


def card(content, on_click=None, bg=th.WHITE, border_color=th.LINE) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=bg,
        border=ft.border.all(1, border_color),
        border_radius=16,
        padding=16,
        on_click=on_click,
        ink=on_click is not None,
    )


def chip(label: str, kind: str = "neutral", icon=None) -> ft.Container:
    bg, fg = _CHIPS[kind]
    contenu = []
    if icon:
        contenu.append(ft.Icon(icon, size=20, color=fg))
    contenu.append(ft.Text(label, size=16, weight=BOLD, color=fg))
    return ft.Container(
        content=ft.Row(contenu, spacing=6, tight=True),
        bgcolor=bg,
        border_radius=20,
        padding=ft.padding.symmetric(horizontal=12, vertical=6),
    )


def avatar(nom: str, radius: int = 26) -> ft.CircleAvatar:
    couleur = th.AVATAR_COLORS[sum(map(ord, nom)) % len(th.AVATAR_COLORS)]
    return ft.CircleAvatar(
        content=ft.Text(initials(nom), size=radius * 0.7, weight=BOLD, color=th.WHITE),
        radius=radius,
        bgcolor=couleur,
    )


def option_card(label: str, selected: bool, on_click) -> ft.Container:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(ft.Icons.CHECK_CIRCLE if selected else ft.Icons.RADIO_BUTTON_UNCHECKED,
                        size=32, color=th.GREEN if selected else th.MUTED),
                ft.Text(label, size=22, weight=BOLD if selected else None, color=th.INK, expand=True),
            ],
            spacing=16,
        ),
        bgcolor=th.GREEN_LIGHT if selected else th.WHITE,
        border=ft.border.all(3 if selected else 1, th.GREEN if selected else th.LINE),
        border_radius=16,
        padding=ft.padding.symmetric(horizontal=20, vertical=18),
        on_click=on_click,
        ink=True,
    )


def field(label, value="", keyboard=None, hint=None, on_change=None, on_submit=None,
          autofocus=False, words=False) -> ft.TextField:
    return ft.TextField(
        label=label,
        value=value,
        hint_text=hint,
        text_size=22,
        label_style=ft.TextStyle(size=18),
        keyboard_type=keyboard or ft.KeyboardType.TEXT,
        capitalization=ft.TextCapitalization.WORDS if words else ft.TextCapitalization.NONE,
        filled=True,
        bgcolor=th.WHITE,
        border_radius=12,
        border_color=th.LINE,
        focused_border_color=th.GREEN,
        content_padding=ft.padding.all(16),
        autofocus=autofocus,
        on_change=on_change,
        on_submit=on_submit,
    )


def base_view(app, route, titre, controls, back=True, on_back=None) -> ft.View:
    """Écran standard : barre verte avec « Retour » (icône + mot), contenu qui défile."""
    leading = None
    if back:
        leading = ft.TextButton(
            text=app.t("back"),
            icon=ft.Icons.ARROW_BACK,
            icon_color=th.WHITE,
            style=ft.ButtonStyle(color=th.WHITE, text_style=ft.TextStyle(size=18, weight=BOLD)),
            on_click=on_back or (lambda e: app.back()),
        )
    appbar = ft.AppBar(
        leading=leading,
        leading_width=130 if back else 0,
        title=ft.Text(titre, size=22, weight=BOLD, color=th.WHITE),
        bgcolor=th.GREEN,
        center_title=False,
        toolbar_height=64,
    )
    return ft.View(
        route=route,
        controls=[ft.Column(controls, spacing=16, scroll=ft.ScrollMode.AUTO, expand=True)],
        appbar=appbar,
        bgcolor=th.BG,
        padding=ft.padding.only(left=20, right=20, top=16, bottom=24),
    )


def error_view(app, route, code) -> ft.View:
    return base_view(app, route, app.t("app_name"), [
        card(text(app.t(f"err_{code}"), size=20, color=th.INK)),
    ])


def toast(app, message: str, error: bool = False) -> None:
    app.page.open(ft.SnackBar(
        content=ft.Text(message, size=18, color=th.WHITE),
        bgcolor=th.RED if error else th.GREEN_DARK,
        duration=3500,
    ))


def confirm(app, titre, message, on_yes, yes_label, danger=False) -> None:
    page = app.page
    holder = {}

    def fermer(e=None):
        page.close(holder["dlg"])

    def oui(e):
        page.close(holder["dlg"])
        on_yes()

    holder["dlg"] = ft.AlertDialog(
        modal=True,
        title=ft.Text(titre, size=24, weight=BOLD),
        content=ft.Text(message, size=19),
        actions=[
            ft.TextButton(text=app.t("cancel"), on_click=fermer,
                          style=ft.ButtonStyle(text_style=ft.TextStyle(size=19))),
            ft.FilledButton(text=yes_label, on_click=oui,
                            style=ft.ButtonStyle(bgcolor=th.RED if danger else th.GREEN, color=th.WHITE,
                                                 text_style=ft.TextStyle(size=19, weight=BOLD))),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(holder["dlg"])
