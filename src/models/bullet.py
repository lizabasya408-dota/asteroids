"""Пуля — жёлтая палочка, летит вверх."""

from __future__ import annotations

from src import config
from src.models.block import Block


class Bullet(Block):
    """Пуля вылетает из верха игрока и летит вверх с постоянной скоростью."""

    def __init__(self, x: float, y: float) -> None:
        """Создать пулю с центром в ``(x, y)``; минус у скорости — вверх."""
        super().__init__(x, y, config.BULLET_WIDTH, config.BULLET_HEIGHT,
                         vy=-config.BULLET_SPEED)

    @property
    def gone(self) -> bool:
        """Улетела ли пуля за верхний край поля."""
        return self.bottom < 0
