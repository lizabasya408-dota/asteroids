"""Астероид — красный прямоугольник, падает сверху вниз."""

from __future__ import annotations

from src import config
from src.models.block import Block


class Rock(Block):
    """Астероид появляется над полем и падает вниз со своей скоростью."""

    def __init__(self, x: float, speed: float) -> None:
        """Создать астероид над верхним краем, в столбце ``x``."""
        super().__init__(x, -config.ROCK_HEIGHT / 2, config.ROCK_WIDTH,
                         config.ROCK_HEIGHT, vy=speed)

    @property
    def gone(self) -> bool:
        """Упал ли астероид за нижний край поля."""
        return self.top > config.HEIGHT
