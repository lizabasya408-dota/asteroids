"""Игрок — зелёный прямоугольник внизу поля."""

from __future__ import annotations

from src import config
from src.models.block import Block


class Player(Block):
    """Игрок: ездит влево и вправо по низу поля и стреляет вверх.

    ``cooldown`` — сколько секунд ещё ждать до следующего выстрела.
    """

    def __init__(self) -> None:
        """Поставить игрока по центру внизу поля."""
        y = (config.HEIGHT - config.PLAYER_BOTTOM_GAP
             - config.PLAYER_HEIGHT / 2)
        super().__init__(config.WIDTH / 2, y, config.PLAYER_WIDTH,
                         config.PLAYER_HEIGHT)
        self.cooldown = 0.0

    def steer(self, direction: int, dt: float) -> None:
        """Сдвинуться: ``direction`` = −1 — влево, +1 — вправо, 0 — стоять.

        Игрок не выезжает за края поля: ``min`` и ``max`` держат
        его центр между левой и правой границами.
        """
        self.x += direction * config.PLAYER_SPEED * dt
        half = self.width / 2
        self.x = min(max(self.x, half), config.WIDTH - half)

    def tick(self, dt: float) -> None:
        """Отсчитать время перезарядки (не ниже нуля)."""
        self.cooldown = max(0.0, self.cooldown - dt)

    @property
    def ready(self) -> bool:
        """Можно ли уже стрелять."""
        return self.cooldown == 0
