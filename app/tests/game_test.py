import unittest
import pygame
import app.board as board
import app.game as game


class MockScreen():
    def __init__(self):
        self.get_width = lambda: 100
        self.get_height = lambda: 100


class MockMain():
    def __init__(self):
        self.screen = MockScreen()


class Data:
    pass


class GameTest(unittest.TestCase):
    def setUp(self):
        pygame.font.init()
        self.dut = game.Game(MockMain())

    def test_game_setup(self):
        self.assertEqual(len(self.dut.players()), 0)

    def test_game_join(self):
        data = Data()
        data.id = "DEADBEEF"
        data.display_name = "meow"
        self.dut.join(data)
        self.assertEqual(len(self.dut.players()), 1)
        self.assertEqual(self.dut.players()[data.id].display_name, data.display_name)

    def test_get_winners(self):
        data = Data()
        data.id = "DEADBEEF"
        data.display_name = "meow"
        self.dut.join(data)
        data = Data()
        data.id = "SQUID"
        data.display_name = "also_meow"
        self.dut.join(data)
        self.dut._players['SQUID'].score = 100
        self.dut._players['SQUID'].is_alive = False
        self.dut._players['DEADBEEF'].score = 50

        winners = self.dut.get_winners()
        self.assertEqual(len(winners), 1)
        self.assertEqual(winners[0].id, "DEADBEEF")

    def test_game_can_update(self):
        data = Data()
        data.id = "DEADBEEF"
        data.display_name = "meow"
        self.dut.join(data)
        player = self.dut.players()["DEADBEEF"]

        _board = self.dut.board.board
        _board[2][1].alive = True
        _board[2][1].color = player.color
        _board[0][1].alive = True
        _board[0][1].color = player.color
        _board[1][0].alive = True
        _board[1][0].color = player.color

        self.dut.update()
        self.assertTrue(_board[1][1].alive)
        self.assertEqual(_board[1][1].color, player.color)


if __name__ == '__main__':
    unittest.main()
