import unittest
import pygame
import app.board as board

from app.config import CELL_SIZE


class BoardTest(unittest.TestCase):
    def test_board_can_update_cells(self):
        dut = board.Board(pygame.Vector2(3, 3))
        dut.board[2][1].alive = True
        dut.board[0][1].alive = True
        dut.board[1][0].alive = True
        dut.update()
        self.assertTrue(dut.board[1][1].alive)

    def test_board_can_score(self):
        dut = board.Board(pygame.Vector2(3, 3))
        dut.board[2][1].alive = True
        dut.board[2][1].color = "red"
        dut.board[0][1].alive = True
        dut.board[0][1].color = "red"
        dut.board[1][0].alive = True
        dut.board[1][0].color = "red"

        dut.score()
        expected_score = int((3 / 9) * 10000)
        self.assertEqual(dut.score(), {"red": expected_score})

    def test_board_can_reset(self):
        dut = board.Board(pygame.Vector2(3, 3))
        dut.board[2][1].alive = True
        dut.reset()
        self.assertFalse(dut.board[2][1].alive)

    def test_board_can_kick(self):
        dut = board.Board(pygame.Vector2(3, 3))
        dut.board[2][1].alive = True
        dut.board[2][1].color = "red"
        dut.kick("red")
        self.assertFalse(dut.board[2][1].alive)
        self.assertEqual(dut.board[2][1].color, "black")

    def test_board_can_get_colliding_cell(self):
        dut = board.Board(pygame.Vector2(3, 3))
        dut.board[1][1].alive = True
        self.assertFalse(dut.at((0,0)).alive)
        self.assertTrue(dut.at((CELL_SIZE + 1, CELL_SIZE + 1)).alive)


if __name__ == '__main__':
    unittest.main()
