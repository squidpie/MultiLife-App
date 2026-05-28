import decimal
import pygame

from ui import UIButton, UIComp
from config import POOL_MAX


class ScoreBoard(UIComp):
    def __init__(self, parent, pos, size):
        self.font = pygame.font.Font(size=32)
        super().__init__(self)
        self.parent = parent
        self.pos = pygame.Vector2(pos)
        self.size = pygame.Vector2(size)
        self.rect = pygame.Rect(self.pos, self.size)

    def draw(self, surface: pygame.Surface):
        self.objs = []
        i = 0
        for (_, player) in self.parent.players().items():
            rect = pygame.Rect((self.pos.x, self.pos.y + (i * 100)), (350, 75))
            border = pygame.Rect((rect.topleft - pygame.Vector2(1, 1)), (rect.width + 2, rect.height + 2))
            pygame.draw.rect(surface, "grey20", rect, border_radius = int(rect.height / 12))
            pygame.draw.rect(surface, "slategrey", border, width = 2, border_radius = int(border.height/8))
            self._populate_player_card(surface, player, rect)
            i += 1
        super().draw(surface)

    def _populate_player_card(self, surface, player, rect):
        topleft = pygame.Vector2(rect.topleft)
        self._draw_name(surface, player, topleft)
        self._draw_pool(surface, player, topleft)
        self._draw_score(surface, player, topleft)
        self._draw_kickbtn(player, topleft)

    def _draw_name(self, surface, player, topleft):
        display_name = player.display_name if len(player.display_name) < 19 else player.display_name[:15] + "..."
        name = self.font.render(display_name, 1, "white")
        pos = topleft + pygame.Vector2(8, 13)
        surface.blit(name, pos)

    @staticmethod
    def _draw_pool(surface, player, topleft):
        pos = topleft + pygame.Vector2(10, 50)
        pool_outline = pygame.Rect(pos, (200, 15))
        pool_fill = pygame.Rect(pos + pygame.Vector2(1, 1), (198 * (player.pool / POOL_MAX), 13))
        pygame.draw.rect(surface, "lightblue", pool_outline, width=1)
        pygame.draw.rect(surface, "lightblue", pool_fill)

    def _draw_score(self, surface, player, topleft):
        stringified_score = self._stringify_score(player.score)
        font = pygame.font.Font(size=(85 - (6 * (len(stringified_score) - 1))))
        score = font.render(stringified_score, 1, player.color)
        pos = topleft + pygame.Vector2(225, 5 + score.get_height() / 3)
        surface.blit(score, pos)

    def _draw_kickbtn(self, player, topleft):
        kickbtn = (UIButton(self, "x", "grey20", pygame.Rect((topleft.x + 325, topleft.y + 5),(15, 15)), lambda event: self.parent.kick(player), admin=True))
        self.add(kickbtn)


    @staticmethod
    def _stringify_score(score):
        if score < 1000:
            stringified_score = f"{score}"
        else:
            decimal.getcontext().rounding = decimal.ROUND_FLOOR
            decimal.getcontext().prec = 1
            stringified_score = f"{decimal.Decimal(f"{score / 1000}"):.1f}K"
        return stringified_score
