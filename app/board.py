import pygame

from config import BOARD_SIZE
from cell import Cell
from config import CELL_SIZE


class Board:
    def __init__(self, size, offset=pygame.Vector2(0, 0)):
        self.size = size
        self.board = [[Cell(x, y, offset) for y in range(int(size.y))] for x in range(int(size.x))]
        self._link()
        self.rect = pygame.Rect(offset.x, offset.y, size.x * CELL_SIZE, size.y * CELL_SIZE)

    def __str__(self):
        stringify = ""
        for row in self.board:
            for cell in row:
                stringify += cell.__str__()
        return stringify

    def draw(self, surface):
        for row in self.board:
            for cell in row:
                cell.draw(surface)

    def update(self):
        self._sync()
        self._update()

    def at(self, pos):
        for row in self.board:
            for cell in row:
                if cell.shape.collidepoint(pos):
                    return cell
        return Cell(0, 0, pygame.Vector2(0, 0))

    def score(self):
        score = dict()
        for row in self.board:
            for cell in row:
                if cell.color in score.keys():
                    score[cell.color] += 1
                else:
                    score.update({cell.color: 1})

        del score["black"]
        for color in score:
            (x, y) = self.size
            score[color] = int((score[color] / (x * y)) * 10000)
        return score

    def reset(self):
        for row in self.board:
            for cell in row:
                cell.clear()

    def kick(self, color):
        for row in self.board:
            for cell in row:
                if color in [cell.color, cell.next_color]:
                    cell.clear()

    def _sync(self):
        for row in self.board:
            for cell in row:
                cell.sync()

    def _update(self):
        for row in self.board:
            for cell in row:
                cell.update()

    def _link(self):
        for row in self.board:
            for cell in row:
                x = int(cell.index.x)
                y = int(cell.index.y)

                neighbors = [
                    self.board[x][int((y + 1) % self.size.y)],
                    self.board[x][int((y - 1) % self.size.y)],
                    self.board[int((x + 1) % self.size.x)][y],
                    self.board[int((x - 1) % self.size.x)][y],
                    self.board[int((x + 1) % self.size.x)][int((y + 1) % self.size.y)],
                    self.board[int((x - 1) % self.size.x)][int((y - 1) % self.size.y)],
                    self.board[int((x + 1) % self.size.x)][int((y - 1) % self.size.y)],
                    self.board[int((x - 1) % self.size.x)][int((y + 1) % self.size.y)],
                ]

                cell.link(neighbors)
