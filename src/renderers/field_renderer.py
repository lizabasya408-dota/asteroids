"""Рисование поля: игрок, астероиды, пули и надписи."""

from __future__ import annotations

import tkinter as tk

from src import config
from src.models.block import Block
from src.models.game import OVER, PAUSED, Game


class FieldRenderer:
    """Рисует игру на холсте прямоугольниками.

    Прямоугольник для каждого объекта создаётся один раз, а потом
    каждый кадр только переставляется (``coords``). Прямоугольники
    исчезнувших объектов удаляются. Так быстрее, чем стирать и рисовать
    всё заново, и анимация не дёргается.
    """

    def __init__(self, canvas: tk.Canvas) -> None:
        """Запомнить холст и создать прямоугольник игрока и надпись."""
        self.canvas = canvas
        self.items: dict[Block, int] = {}     # объект → его прямоугольник
        self.message = canvas.create_text(
            config.WIDTH / 2, config.HEIGHT / 2, text="", justify="center",
            fill=config.TEXT_COLOR, font=("Helvetica", 22, "bold"))

    def draw(self, game: Game) -> None:
        """Нарисовать текущее состояние игры."""
        shown = {}
        shown[game.player] = config.PLAYER_COLOR
        for rock in game.rocks:
            shown[rock] = config.ROCK_COLOR
        for bullet in game.bullets:
            shown[bullet] = config.BULLET_COLOR
        # Убрать прямоугольники тех, кого больше нет (сбили или улетел).
        for block in [b for b in self.items if b not in shown]:
            self.canvas.delete(self.items.pop(block))
        for block, color in shown.items():
            self._place(block, color)
        self._draw_message(game)

    def _place(self, block: Block, color: str) -> None:
        """Создать прямоугольник объекта или передвинуть уже созданный."""
        corners = (block.left, block.top, block.right, block.bottom)
        if block in self.items:
            self.canvas.coords(self.items[block], *corners)
        else:
            self.items[block] = self.canvas.create_rectangle(
                *corners, fill=color, width=0)

    def _draw_message(self, game: Game) -> None:
        """Надпись по центру: только на паузе и после конца игры."""
        if game.state == PAUSED:
            text = "ПАУЗА\n\nEsc — продолжить"
        elif game.state == OVER:
            text = (f"ИГРА ОКОНЧЕНА\n\nОчки: {game.score}\n\n"
                    "Enter — играть ещё раз")
        else:
            text = ""
        self.canvas.itemconfigure(self.message, text=text)
        self.canvas.tag_raise(self.message)
