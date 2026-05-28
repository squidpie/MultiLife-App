import pygame
import unittest

import app.scoreboard as scoreboard


class MockPlayer:
    color = "red"
    id = "DEADBEEF"
    display_name = "Meow"
    score = 100
    pool = 10


class MockGame():
    @staticmethod
    def players():
        return {"DEADBEF": MockPlayer()}


class ScoreBoardTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.game = MockGame()

    def test_scoreboard_can_init(self):
        dut = scoreboard.ScoreBoard(self.game, (0, 0), (0, 0))
        self.assertTrue(dut != None)

    def test_scoreboard_can_draw(self):
        dut = scoreboard.ScoreBoard(self.game, (0, 0), (100, 100))
        surface = pygame.display.set_mode((500, 500))
        surface.fill("slategray3")
        dut.draw(surface)
        pygame.display.flip()
        self.assertEqual(surface.get_at((10, 10)), pygame.Color("grey20"))

if __name__ == '__main__':
    unittest.main()
