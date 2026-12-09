"""Прямоугольник на поле — общий предок игрока, пули и астероида."""

from __future__ import annotations


class Block:
    """Прямоугольник с положением, размером и скоростью.

    ``x``, ``y`` — центр прямоугольника, ``width``, ``height`` — размер,
    ``vx``, ``vy`` — скорость в пикселях в секунду. Ось Y на экране
    направлена вниз: ``vy > 0`` — движение вниз, ``vy < 0`` — вверх.
    """

    def __init__(self, x: float, y: float, width: float, height: float,
                 vx: float = 0.0, vy: float = 0.0) -> None:
        """Создать прямоугольник с центром в точке ``(x, y)``."""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.vx = vx
        self.vy = vy

    @property
    def left(self) -> float:
        """Левый край."""
        return self.x - self.width / 2

    @property
    def right(self) -> float:
        """Правый край."""
        return self.x + self.width / 2

    @property
    def top(self) -> float:
        """Верхний край."""
        return self.y - self.height / 2

    @property
    def bottom(self) -> float:
        """Нижний край."""
        return self.y + self.height / 2

    def move(self, dt: float) -> None:
        """Сдвинуться за ``dt``: новое место = старое + скорость × время."""
        self.x += self.vx * dt
        self.y += self.vy * dt

    def overlaps(self, other: Block) -> bool:
        """Пересекаются ли два прямоугольника.

        Прямоугольники НЕ пересекаются, если один целиком левее,
        правее, выше или ниже другого. Во всех остальных случаях —
        пересекаются.
        """
        return not (self.right <= other.left or self.left >= other.right
                    or self.bottom <= other.top or self.top >= other.bottom)
