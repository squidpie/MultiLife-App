import pygame
from config import CELL_SIZE


class Cell():
    def __init__(self, x, y, offset):
        self.neighbors = []
        self.alive = False
        self.next_alive = self.alive
        self.color = "black"
        self.next_color = self.color
        self.index = pygame.Vector2(x, y)
        self.shape = pygame.Rect((self.index.x * CELL_SIZE + offset.x,
                                  self.index.y * CELL_SIZE + offset.y),
                                 (CELL_SIZE, CELL_SIZE))

    def __str__(self):
        return f"{self.color.__hash__()}{1 if self.alive else 0}"

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.shape, width=0 if self.alive else 1)

    def update(self):
        self.color = self.next_color
        self.alive = self.next_alive

    def sync(self):
        friends = len([n for n in self._live_neighbors() if self.color == "black" or n.color == self.color])
        if self.alive and friends < 2:
            self.die()
        if self.alive and friends > 3:
            self.die()
        if not self.alive and friends == 3:
            self.next_color = self._get_spawn_color()
            self.spawn()

        enemies = len([n for n in self._live_neighbors() if n.color != self.color])
        if self.alive and enemies > friends:
            self.die()
        elif self.alive and self.next_alive and enemies == 3:
            self.next_color = self._get_convert_color()

    def toggle(self, player):
        # Check condition before assigning color
        if not player.pool and self.alive and self.color == player.color:
            self.alive = not self.alive
            self.next_alive = self.alive
            player.root.update_pool(1)

        color = player.color
        self.color = color if self.color == "black" else self.color
        # player.pool is the local unmodified version
        if self.color == color and player.pool:
            self.alive = not self.alive
            self.next_alive = self.alive
            player.root.update_pool(1 if not self.alive else -1)

        if not self.alive:
            self.color = "black"

        self.next_color = self.color

    def spawn(self):
        self.next_alive = True

    def clear(self):
        self.die()
        self.color = "black"
        self.alive = False

    def die(self):
        self.next_color = "black"
        self.next_alive = False

    def link(self, neighbors):
        self.neighbors = neighbors

    def _live_neighbors(self):
        return [n for n in self.neighbors if n.alive]

    def _get_spawn_color(self):
        colors = dict()
        for n in self._live_neighbors():
            if n.color not in colors:
                colors.update({n.color: 1})
            else:
                colors[n.color] += 1
        return max(colors, key=lambda key: colors[key])

    def _get_convert_color(self):
        colors = dict()
        for n in self._live_neighbors():
            if n.color == self.color:
                continue
            if n.color not in colors:
                colors.update({n.color: 1})
            else:
                colors[n.color] += 1
        return max(colors, key=lambda key: colors[key])

    def __eq__(self, other):
        if not (len(self.neighbors) == len(other.neighbors)):
            return False

        for n1 in self.neighbors:
            for n2 in other.neighbors:
                if n2 == self:
                    return False
                elif not (n1 == n2):
                    return False

        return (self.index == other.index) and (self.shape == other.shape)
