"""Тесты правил игры (без окна)."""

import random
import unittest

from src import config
from src.models.block import Block
from src.models.bullet import Bullet
from src.models.game import OVER, PAUSED, PLAYING, Controls, Game
from src.models.player import Player
from src.models.rock import Rock

DT = 1 / 60


class BlockTest(unittest.TestCase):
    """Прямоугольники."""

    def test_move(self):
        """Новое место = старое + скорость × время."""
        block = Block(10, 10, 4, 4, vx=60, vy=-120)
        block.move(0.5)
        self.assertEqual((block.x, block.y), (40, -50))

    def test_overlaps(self):
        """Пересекаются, только если заходят друг на друга."""
        a = Block(0, 0, 10, 10)
        self.assertTrue(a.overlaps(Block(8, 0, 10, 10)))
        self.assertFalse(a.overlaps(Block(10, 0, 10, 10)))
        self.assertFalse(a.overlaps(Block(0, 30, 10, 10)))


class PlayerTest(unittest.TestCase):
    """Игрок."""

    def test_starts_at_bottom_center(self):
        """Игрок по центру внизу поля."""
        player = Player()
        self.assertEqual(player.x, config.WIDTH / 2)
        self.assertLess(player.bottom, config.HEIGHT)
        self.assertGreater(player.top, config.HEIGHT * 0.8)

    def test_stays_inside_field(self):
        """Игрок не выезжает за края поля."""
        player = Player()
        player.steer(-1, 100)
        self.assertEqual(player.left, 0)
        player.steer(+1, 100)
        self.assertEqual(player.right, config.WIDTH)


class GameTest(unittest.TestCase):
    """Правила."""

    def setUp(self):
        """Игра с предсказуемой «случайностью»."""
        self.game = Game(random.Random(1))
        self.game.spawn_timer = 1000      # новые астероиды не мешают

    def test_new_game(self):
        """В начале 0 очков, 3 жизни, пусто."""
        self.assertEqual(self.game.state, PLAYING)
        self.assertEqual((self.game.score, self.game.lives), (0, 3))
        self.assertEqual((self.game.rocks, self.game.bullets), ([], []))

    def test_rocks_fall_from_top(self):
        """Астероид появляется над полем и падает вниз."""
        rock = self.game.spawn_rock()
        self.assertLess(rock.bottom, 1)
        y = rock.y
        self.game.update(DT, Controls())
        self.assertGreater(rock.y, y)

    def test_rocks_appear_over_time(self):
        """Со временем астероиды появляются сами."""
        self.game.spawn_timer = 0
        for _ in range(120):
            self.game.update(DT, Controls())
        self.assertGreater(len(self.game.rocks), 1)

    def test_shoot_goes_up_with_pause(self):
        """Пуля летит вверх; сразу второй выстрел нельзя."""
        self.game.update(DT, Controls(fire=True))
        self.game.update(DT, Controls(fire=True))
        self.assertEqual(len(self.game.bullets), 1)
        self.assertLess(self.game.bullets[0].vy, 0)

    def test_bullet_hits_rock(self):
        """Попадание: пуля и астероид исчезают, +1 очко."""
        rock = Rock(300, 0)
        rock.y = 300
        self.game.rocks.append(rock)
        self.game.bullets.append(Bullet(300, 310))
        self.game.update(DT, Controls())
        self.assertEqual(self.game.score, 1)
        self.assertEqual((self.game.rocks, self.game.bullets), ([], []))

    def test_rock_hits_player(self):
        """Астероид врезался в игрока: −1 жизнь, астероид исчезает."""
        rock = Rock(self.game.player.x, 0)
        rock.y = self.game.player.y
        self.game.rocks.append(rock)
        self.game.update(DT, Controls())
        self.assertEqual(self.game.lives, 2)
        self.assertEqual(self.game.rocks, [])

    def test_game_over_and_restart(self):
        """Жизни кончились — конец игры; start() начинает заново."""
        self.game.lives = 1
        rock = Rock(self.game.player.x, 0)
        rock.y = self.game.player.y
        self.game.rocks.append(rock)
        self.game.update(DT, Controls())
        self.assertEqual(self.game.state, OVER)
        self.game.start()
        self.assertEqual((self.game.state, self.game.lives), (PLAYING, 3))

    def test_fallen_rock_is_removed(self):
        """Упавший за нижний край астероид удаляется."""
        rock = Rock(20, 0)
        rock.y = config.HEIGHT + 100
        self.game.rocks.append(rock)
        self.game.update(DT, Controls())
        self.assertEqual(self.game.rocks, [])

    def test_pause(self):
        """На паузе ничего не движется."""
        rock = self.game.spawn_rock()
        self.game.toggle_pause()
        self.assertEqual(self.game.state, PAUSED)
        y = rock.y
        self.game.update(1.0, Controls())
        self.assertEqual(rock.y, y)


if __name__ == "__main__":
    unittest.main()
