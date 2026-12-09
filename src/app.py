"""Окно игры, клавиши и главный цикл."""

from __future__ import annotations

import time
import tkinter as tk

from src import config
from src.models.game import OVER, Controls, Game
from src.renderers.field_renderer import FieldRenderer
from src.widgets.title_bar import TitleBar


class AsteroidsApp:
    """Приложение «Простые астероиды»: окно, холст, игра и клавиши."""

    def __init__(self) -> None:
        """Создать окно, холст, игру и подписаться на клавиши."""
        self.root = tk.Tk()
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(self.root, width=config.WIDTH,
                                height=config.HEIGHT, bg=config.BACKGROUND,
                                highlightthickness=0)
        self.canvas.pack()
        self.game = Game()
        self.renderer = FieldRenderer(self.canvas)
        self.title = TitleBar(self.root)
        self.held: set[str] = set()      # названия зажатых клавиш

        self.root.bind("<KeyPress>", self.on_press)
        self.root.bind("<KeyRelease>", self.on_release)
        # Окно потеряло фокус — считаем, что все клавиши отпустили.
        self.root.bind("<FocusOut>", lambda event: self.held.clear())
        self.last = time.perf_counter()

    def controls(self) -> Controls:
        """Перевести зажатые клавиши в команды для игры.

        ``keysym`` — название клавиши; оно не зависит от раскладки.
        """
        return Controls(left="Left" in self.held,
                        right="Right" in self.held,
                        fire="space" in self.held)

    def on_press(self, event: tk.Event) -> None:
        """Клавиша нажата: Esc — пауза, Enter — новая игра после конца."""
        if event.keysym == "Escape":
            self.game.toggle_pause()
        elif event.keysym == "Return" and self.game.state == OVER:
            self.game.start()
        else:
            self.held.add(event.keysym)

    def on_release(self, event: tk.Event) -> None:
        """Клавиша отпущена — забыть её."""
        self.held.discard(event.keysym)

    def tick(self) -> None:
        """Один кадр: сколько прошло времени → шаг игры → рисование.

        В конце ``root.after`` ставит «будильник»: через 16 мс вызвать
        ``tick`` снова. Так получается около 60 кадров в секунду.
        """
        now = time.perf_counter()
        dt = min(now - self.last, config.MAX_STEP)
        self.last = now
        self.game.update(dt, self.controls())
        self.renderer.draw(self.game)
        self.title.show(self.game)
        self.root.after(config.FRAME_MS, self.tick)

    def run(self) -> None:
        """Нарисовать первый кадр и запустить окно."""
        self.tick()
        self.root.mainloop()
