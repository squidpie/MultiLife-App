import copy
import functools
import pygame
import random
from abc import ABC, abstractmethod

from config import COLORS, CELL_SIZE


class Render:
    pos = None
    render = None


class Shape:
    shape = None
    color = None
    width = 0


class UIObj(ABC):
    def __init__(self, parent, name, shape):
        self.parent = parent
        self.shape = shape
        self.name = name
        setattr(parent, self.name, self)

    @abstractmethod
    def draw(self, surface):
        pass

    @abstractmethod
    def interact(self, data, admin=False):
        pass


class UIButton(UIObj):
    def __init__(self, parent, name, color, shape: pygame.Rect, callback, width=0, font=None, admin=False):
        super().__init__(parent, name, shape)
        self.color = color
        self.width = width
        self.callback = callback
        self.font = self.parent.font if not font else font
        self.admin = admin

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.shape, width=self.width, border_radius=int(self.shape.height / 10))
        pygame.draw.rect(surface, "grey20",
                         (self.shape.topleft - pygame.Vector2(2, 2), (self.shape.width + 4, self.shape.height + 4)),
                         width=2, border_radius=int(self.shape.height / 8))
        label = self.font.render(self.name, 1, "white")
        label_pos = pygame.Vector2(self.shape.center) - pygame.Vector2(label.get_clip().center)
        surface.blit(label, label_pos)

    def interact(self, event, admin=False):
        if self.admin and not admin:
            return None
        return self.callback(event)


class UILogo(UIObj):
    class Dot:
        def __init__(self, topleft, offset, cell_size=pygame.Vector2(CELL_SIZE / 2, CELL_SIZE / 2)):
            self.topleft = topleft
            self.offset = offset
            self.cell_size = cell_size
            self.shape = pygame.Rect(self.topleft + self.offset, self.cell_size)

    def __init__(self, parent, name, shape):
        super().__init__(parent, name, shape)
        self.colors = copy.deepcopy(COLORS)
        self._jumble_colors()
        self.cell_size = pygame.Vector2(CELL_SIZE / 2, CELL_SIZE / 2)

        self.multi_array = [
            [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            [1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
            [1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0],
            [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1],
            [1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1],
            [1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1]
        ]

        self.life_array = [
            [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0],
            [0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1],
            [0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1, 0],
            [0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0],
            [0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1]
        ]

    def draw(self, surface):
        c = 0
        for (j, row) in enumerate(self.multi_array):
            for (k, flag) in enumerate(row):
                if not flag:
                    continue
                dot = self.Dot(self.shape.topleft, pygame.Vector2(self.cell_size.x * k, self.cell_size.y * j))
                pygame.draw.rect(surface, self.colors[c], dot.shape)
                pygame.draw.rect(surface, "grey20", dot.shape, width=1)
                c = c + 1 if c < len(self.colors) - 1 else 0

        offset = pygame.Vector2(self.cell_size.x * len(self.multi_array[0]), 0)
        life_topleft = self.shape.topleft + offset
        for (j, row) in enumerate(self.life_array):
            for (k, flag) in enumerate(row):
                if not flag:
                    continue
                dot = self.Dot(life_topleft, pygame.Vector2(self.cell_size.x * k, self.cell_size.y * j))
                pygame.draw.rect(surface, "grey20", dot.shape)

    def interact(self, _event, _admin=False):
        self._jumble_colors()

    def _jumble_colors(self):
        random.shuffle(self.colors)


class UIComp:
    def __init__(self, parent, objs=None):
        self.parent = parent
        self.font = self.parent.font
        self.objs = objs if objs else []

    def draw(self, surface):
        for obj in self.objs:
            obj.draw(surface)

    def add(self, obj):
        self.objs.append(obj)

    def delete(self, obj):
        self.objs.remove(obj)

    def collidepoint(self, pos):
        collide = False
        for obj in self.objs:
            collide |= obj.shape.collidepoint(pos)
        return collide

    def interact(self, event, admin=False):
        for obj in self.objs:
            if obj.shape.collidepoint(event.pos): obj.interact(event, admin)


class UI:
    def __init__(self, parent):
        self.parent = parent
        self.surface = parent.surface
        self.text_queue = []
        self.obj_queue = []
        self.restart_obj = None
        self.join_btn = None

        self.font = pygame.font.Font(pygame.font.get_default_font(), 30)

        self.left = UIComp(self)
        self.logo = UIComp(self)
        self.comps = [self.left, self.logo]

        self._init_left_ui()
        self._init_logo()

    def _init_left_ui(self):
        self.left.add(
            UIButton(self.left, "pause", "gray20", pygame.Rect(25, 900, 300, 75), self.parent.pause, admin=True))
        self.left.add(
            UIButton(self.left, "new game", "gray20", pygame.Rect(25, 500, 300, 75), self.parent.new, admin=True))

    def _init_logo(self):
        self.logo.add(UILogo(self.logo, "logo",
                             pygame.Rect(pygame.Vector2(self.parent.board.rect.bottomright) - pygame.Vector2(450, -12),
                                         (450, 200))))

    def draw(self, surface):
        for comp in self.comps:
            comp.draw(surface)

        local_obj_queue = []
        while len(self.obj_queue):
            obj = self.obj_queue.pop()
            pygame.draw.rect(surface, obj.color, obj.shape, width=obj.width)
            local_obj_queue.append(obj)
        self.obj_queue = local_obj_queue.copy()

        local_queue = []
        while len(self.text_queue):
            text = self.text_queue.pop()
            pos = pygame.Vector2(text.pos(surface)) - pygame.Vector2(
                (text.render.get_width() / 2, text.render.get_height() / 2))
            surface.blit(text.render, pos)
            local_queue.append(text)
        self.text_queue = local_queue.copy()

    def collidepoint(self, pos):
        collide = False
        for comp in self.comps:
            collide |= comp.collidepoint(pos)
        return collide

    def interact(self, event, admin=False):
        for comp in self.comps:
            if comp.collidepoint(event.pos): comp.interact(event, admin)

    def clear(self):
        if self.restart_obj:
            self.left.delete(self.restart_obj)
            self.restart_obj = None
        self.text_queue = []
        self.obj_queue = []

    def draw_game_over(self):
        text = Render()
        text.render = pygame.font.Font(size=200).render("GAME OVER", 1, "red", "grey20")
        text.pos = lambda surface: (surface.get_width() / 2, surface.get_height() / 2 - (text.render.get_height() / 2))
        self.text_queue.append(text)

        subtext = Render()
        subtext.render = pygame.font.Font(size=100).render("Everyone Died!", 1, "red", "grey20")
        subtext.pos = lambda surface: (surface.get_width() / 2,
                                       surface.get_height() / 2 + (text.render.get_height() / 2) - (
                                               subtext.render.get_height() / 2))
        self.text_queue.append(subtext)

        bg = Shape()
        bg.shape = pygame.Rect(
            (self.surface.get_width() / 2 - 525, self.surface.get_height() / 2 - 50 - text.render.get_height()),
            (1050, 300))
        bg.color = "grey20"
        self.obj_queue.append(bg)

        bg_border = Shape()
        bg_border.shape = pygame.Rect(bg.shape.topleft - pygame.Vector2(5, 5), (1060, 310))
        bg_border.color = "black"
        bg_border.width = 5
        self.obj_queue.append(bg_border)

    def draw_winners(self):
        text = Render()
        text.render = pygame.font.Font(size=200).render("~ WINNERS ~", 1, "white", "grey20")
        text.pos = lambda surface: (surface.get_width() / 2, surface.get_height() / 3)
        self.text_queue.append(text)

        winners = self.parent.get_winners()
        entries = []
        for (i, winner) in enumerate(winners):
            entry = Render()
            entry.render = pygame.font.Font(size=100).render(f"{winner.display_name} :: {winner.score}", 1,
                                                             winner.color, "grey20")
            offset = i * (entry.render.get_height() + 10)
            entry.pos = functools.partial(lambda surface, _offset: (surface.get_width() / 2,
                                                                    surface.get_height() / 3 + text.render.get_height() + _offset),
                                          _offset=offset)
            entries.append(entry)
        self.text_queue += entries

        bg = Shape()
        bg.shape = pygame.Rect((self.surface.get_width() / 2 - 525, self.surface.get_height() / 3 - 75),
                               (1050, 300 + 50 * len(entries)))
        bg.color = "grey20"
        self.obj_queue.append(bg)

        bg_border = Shape()
        bg_border.shape = pygame.Rect(bg.shape.topleft - pygame.Vector2(5, 5), (1060, 310 + 50 * len(entries)))
        bg_border.color = "black"
        bg_border.width = 5
        self.obj_queue.append(bg_border)

    def draw_restart(self):
        self.restart_obj = UIButton(self.left, "new game", "seagreen", pygame.Rect(25, 500, 300, 75),
                                    self.parent.new)
        self.left.add(self.restart_obj)

    def enable_join(self):
        self.join_btn = UIButton(self.left,
                                 "join",
                                 "seagreen",
                                 pygame.Rect(25, 25, 300, 150),
                                 self.parent.join,
                                 font=pygame.font.Font(size=100))

        self.left.add(self.join_btn)

    def disable_join(self):
        self.left.delete(self.join_btn)
