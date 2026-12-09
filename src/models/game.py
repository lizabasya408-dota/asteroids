"""Правила игры: появление астероидов, выстрелы, попадания, очки, жизни."""

from __future__ import annotations

import random
from dataclasses import dataclass

from src import config
from src.models.bullet import Bullet
from src.models.player import Player
from src.models.rock import Rock

PLAYING = "игра"
PAUSED = "пауза"
OVER = "конец"


@dataclass
class Controls:
    """Какие клавиши сейчас зажаты."""

    left: bool = False
    right: bool = False
    fire: bool = False


class Game:
    """Вся игра без окна и рисования.

    Хранит игрока, список падающих астероидов и список пуль, считает
    очки и жизни. Каждый кадр метод ``update`` двигает всё и проверяет
    столкновения.
    """

    def __init__(self, rng: random.Random | None = None) -> None:
        """Создать игру и сразу начать её."""
        self.rng = rng or random.Random()
        self.best = 0
        self.start()

    def start(self) -> None:
        """Новая игра: 0 очков, 3 жизни, пустое поле, игрок по центру."""
        self.state = PLAYING
        self.score = 0
        self.lives = config.LIVES
        self.player = Player()
        self.rocks: list[Rock] = []
        self.bullets: list[Bullet] = []
        self.spawn_timer = 0.0

    def toggle_pause(self) -> None:
        """Пауза ↔ игра. После конца игры ничего не делает."""
        if self.state == PLAYING:
            self.state = PAUSED
        elif self.state == PAUSED:
            self.state = PLAYING

    # ------------------------------------------------------------------
    # Один шаг игры
    # ------------------------------------------------------------------
    def update(self, dt: float, controls: Controls) -> None:
        """Сделать шаг времени ``dt`` секунд с зажатыми ``controls``."""
        if self.state != PLAYING:
            return
        self._move_player(dt, controls)
        for bullet in self.bullets:
            bullet.move(dt)
        for rock in self.rocks:
            rock.move(dt)
        # Улетевшие за край поля пули и астероиды больше не нужны.
        self.bullets = [b for b in self.bullets if not b.gone]
        self.rocks = [r for r in self.rocks if not r.gone]
        self._spawn(dt)
        self._hit_rocks()
        self._hit_player()

    def _move_player(self, dt: float, controls: Controls) -> None:
        """Сдвинуть игрока стрелками и выстрелить, если зажат пробел."""
        direction = int(controls.right) - int(controls.left)
        self.player.steer(direction, dt)
        self.player.tick(dt)
        if controls.fire and self.player.ready:
            self.shoot()

    def shoot(self) -> Bullet:
        """Выпустить пулю из середины верхнего края игрока."""
        bullet = Bullet(self.player.x,
                        self.player.top - config.BULLET_HEIGHT / 2)
        self.bullets.append(bullet)
        self.player.cooldown = config.SHOT_COOLDOWN
        return bullet

    # ------------------------------------------------------------------
    # Астероиды
    # ------------------------------------------------------------------
    def spawn_interval(self) -> float:
        """Пауза между астероидами: чем больше очков, тем она короче."""
        interval = config.SPAWN_EVERY - config.SPAWN_RAMP * self.score
        return max(config.SPAWN_FASTEST, interval)

    def _spawn(self, dt: float) -> None:
        """По таймеру добавить новый астероид."""
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = self.spawn_interval()
            self.spawn_rock()

    def spawn_rock(self) -> Rock:
        """Астероид в случайном месте по ширине, со случайной скоростью."""
        half = config.ROCK_WIDTH / 2
        x = self.rng.uniform(half, config.WIDTH - half)
        rock = Rock(x, self.rng.uniform(*config.ROCK_SPEED))
        self.rocks.append(rock)
        return rock

    # ------------------------------------------------------------------
    # Столкновения
    # ------------------------------------------------------------------
    def _hit_rocks(self) -> None:
        """Пуля попала в астероид: исчезают оба, +1 очко."""
        for bullet in list(self.bullets):
            for rock in self.rocks:
                if bullet.overlaps(rock):
                    self.bullets.remove(bullet)
                    self.rocks.remove(rock)
                    self.score += config.POINTS_PER_ROCK
                    self.best = max(self.best, self.score)
                    break

    def _hit_player(self) -> None:
        """Астероид врезался в игрока: астероид исчезает, −1 жизнь.

        Когда жизни кончились — конец игры.
        """
        for rock in list(self.rocks):
            if rock.overlaps(self.player):
                self.rocks.remove(rock)
                self.lives -= 1
                if self.lives <= 0:
                    self.lives = 0
                    self.state = OVER
                    return
