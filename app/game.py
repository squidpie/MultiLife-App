import copy
import random

import pygame

from board import Board
from config import POOL_MAX, GAME_LENGTH, SETUP_TIME, BOARD_SIZE, CELL_SIZE, COLORS
from scoreboard import ScoreBoard
from timer import SetupTimer, EndTimer
from ui import UI


class Player:
    def __init__(self, id, display_name, color):
        self.id = id
        self.display_name = display_name
        self.color = color
        self.pool = POOL_MAX
        self.score = 0
        self.is_alive = False

    def update_pool(self, val):
        self.pool += val if self.pool + val <= POOL_MAX else 0


class Game:
    def __init__(self, parent):
        self.surface = parent.screen

        bsize = pygame.Vector2(BOARD_SIZE)
        boffset = pygame.Vector2((self.surface.get_width() / 2 - bsize.x * (CELL_SIZE / 2)),
                                 self.surface.get_height() * .05)
        self.board = Board(bsize, boffset)

        self.ui = UI(self)
        parent.ui = self.ui

        self.scoreboard = ScoreBoard(self, (self.surface.get_width() * .815, (self.surface.get_height() * .1) / 3),
                                     (500, self.surface.get_height() - 250))
        self.setup_timer = SetupTimer(SETUP_TIME)
        self.end_timer = EndTimer(5)

        self._players = dict()
        self.active = False
        self.available_player_colors = copy.deepcopy(COLORS)
        self.generation = 0
        self.last_score_total = 0
        self.history = []
        self.is_static = False

    def join(self, data) -> bool:
        if not len(self.available_player_colors):
            # TODO: Update this to trigger a 'max players reached' ui event
            # self.ui.popup("MAX PLAYERS REACHED", data.pos)
            # print("NO MORE PLAYER COLORS")
            return False
        if data.id in self._players.keys():
            # print("ALREADY JOINED")
            return False
        self._players.update({data.id: Player(data.id, data.display_name, self._random_color())})
        return data.id in self._players.keys()

    def players(self):
        ext_players = copy.deepcopy(self._players)
        for (_id, ext_player) in ext_players.items():
            ext_player.root = self._players[_id]
        return ext_players

    def pause(self, _data):
        self.active = not self.active

    def new(self, _data):
        self.active = False
        self.is_static = False
        self.board.reset()
        self._players = dict()
        self.available_player_colors = copy.deepcopy(COLORS)
        self.generation = 0
        self.ui.clear()
        self.setup_timer.start()
        self.ui.enable_join()
        sound_alert = pygame.mixer.Sound("sound/chime.wav")
        sound_alert.play()

    def update(self):
        self.board.update()

        total = 0
        scores = self.board.score()
        for color in scores:
            total += scores[color]
            for (_, player) in self._players.items():
                if player.color == color:
                    player.score += int(scores[color] * self.generation / GAME_LENGTH)
                    player.is_alive = True

        for (_, player) in self._players.items():
            if player.color not in scores.keys():
                player.is_alive = False

        self.last_score_total = total
        self.is_static = self._is_board_static()
        self.generation += 1
        if not total or self.generation >= GAME_LENGTH:
            self.endgame()

    def draw(self):
        self.board.draw(self.surface)
        self.ui.draw(self.surface)
        self.scoreboard.draw(self.surface)
        self.setup_timer.draw(self.surface)

        gen_text = pygame.font.Font(size=75).render(f"Gen: {self.generation}", 1, "grey20")
        self.surface.blit(gen_text,
                          pygame.Vector2(self.board.rect.midbottom) + pygame.Vector2(-1 * gen_text.get_width() / 2,
                                                                                     gen_text.get_height() / 2))

    def endgame(self):
        self.active = False
        if not self.last_score_total:
            self.ui.draw_game_over()
        else:
            self.ui.draw_winners()

        self.end_timer.start()

    def update_setup_timer(self):
        self.setup_timer.update()
        if self.setup_timer.expired():
            self.active = True
            self.ui.disable_join()

    def update_end_timer(self):
        self.end_timer.update()
        if self.end_timer.expired():
            self.ui.draw_restart()

    def get_winners(self):
        # max = 0
        winners = []
        for (_, player) in self._players.items():
            if not len(winners):
                winners.append(player)
                continue
            for winner in winners.copy():
                if player.score >= winner.score and player.is_alive:
                    winners.append(player)
                    if player.score > winner.score:
                        winners.remove(winner)
        return winners

    def kick(self, player):
        print(f"KICKING {player.display_name}")
        self.board.kick(player.color)
        del self._players[player.id]
        self.available_player_colors.append(player.color)

    def speed(self):
        return 30 if self.is_static and self.active else 120

    def _random_color(self):
        i = random.randint(0, len(self.available_player_colors) - 1)
        color = self.available_player_colors[i]
        self.available_player_colors.remove(color)
        return color

    def _is_board_static(self):
        board_hash = self.board.__str__().__hash__()
        static = True if board_hash in self.history else False
        self.history.append(board_hash)
        return static
