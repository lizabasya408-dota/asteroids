"""Счёт и жизни в заголовке окна."""

from __future__ import annotations

import tkinter as tk

from src.models.game import Game


class TitleBar:
    """Показывает очки, рекорд и жизни в заголовке окна.

    Само поле остаётся чистым, как на картинке из задания: только
    чёрный фон и цветные прямоугольники.
    """

    def __init__(self, root: tk.Tk) -> None:
        """Запомнить окно, чей заголовок будем менять."""
        self.root = root
        self.text = ""

    def show(self, game: Game) -> None:
        """Обновить заголовок, если что-то изменилось."""
        text = (f"Простые астероиды — очки: {game.score}   "
                f"рекорд: {game.best}   жизни: {game.lives}")
        if text != self.text:
            self.root.title(text)
            self.text = text
