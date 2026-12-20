"""Point d'entrée de Coutiza."""
import flet as ft

from coutiza.config import db_path
from coutiza.db import Database
from coutiza.services.tontines import TontineService
from coutiza.ui.app import App


def main(page: ft.Page) -> None:
    app = App(page, TontineService(Database(db_path())))
    app.start()


if __name__ == "__main__":
    ft.app(target=main)
