import unittest
import pygame
import app.cell as cell


class CellTest(unittest.TestCase):
    def test_cell_can_init(self):
        dut = cell.Cell(0, 0, pygame.Vector2(0, 0))
        self.assertEqual(dut.index, pygame.Vector2(0, 0))

    def test_cell_can_be_alive_and_die(self):
        dut = cell.Cell(0, 0, pygame.Vector2(0, 0))
        self.assertEqual(dut.alive, False)
        dut.spawn()
        dut.update()
        self.assertEqual(dut.alive, True)
        dut.die()
        dut.update()
        self.assertEqual(dut.alive, False)

    def test_cell_find_neighbor(self):
        dut = cell.Cell(0, 0, pygame.Vector2(0, 0))
        neighbors = [cell.Cell(1, 0, pygame.Vector2(0, 0)),
                     cell.Cell(0, 1, pygame.Vector2(0, 0))]
        dut.link(neighbors)
        self.assertEqual(dut.neighbors[0], neighbors[0])
        self.assertEqual(dut.neighbors[1], neighbors[1])
        neighbors[0].spawn()
        self.assertTrue(dut.neighbors[0] == neighbors[0])

    def test_cell_can_update(self):
        dut = cell.Cell(1, 1, pygame.Vector2(0, 0))
        neighbors = [cell.Cell(1, 0, pygame.Vector2(0, 0)),
                     cell.Cell(0, 1, pygame.Vector2(0, 0)),
                     cell.Cell(2, 1, pygame.Vector2(0, 0))]
        for n in neighbors:
            n.spawn()
            n.update()

        dut.link(neighbors)
        dut.sync()
        dut.update()
        self.assertTrue(dut.alive)

    def test_cell_follows_rules(self):
        dut = cell.Cell(1, 1, pygame.Vector2(0, 0))
        neighbors = [cell.Cell(1, 0, pygame.Vector2(0, 0)),
                     cell.Cell(0, 1, pygame.Vector2(0, 0)),
                     cell.Cell(2, 1, pygame.Vector2(0, 0))]
        dut.link(neighbors)

        # Dead cells with 3 neighbors spawn
        for n in neighbors:
            n.alive = True

        dut.sync()
        dut.update()
        self.assertTrue(dut.alive)

        # Live cells with 3 neighbors stays alive
        dut.sync()
        dut.update()
        self.assertTrue(dut.alive)

        # Live cells with 2 neighbors stays alive
        neighbors[0].alive = False
        dut.sync()
        dut.update()
        self.assertTrue(dut.alive)

        # Live cell with 1 neighbor dies
        neighbors[1].alive = False
        dut.sync()
        dut.update()
        self.assertFalse(dut.alive)

        # Live cell with no neighbors dies
        dut.alive = True
        for n in neighbors:
            n.alive = False
        dut.sync()
        dut.update()
        self.assertFalse(dut.alive)

    def test_cell_follows_color_rules(self):
        friend = "red"
        enemy = "green"
        neutral = "black"

        dut = cell.Cell(1, 1, pygame.Vector2(0, 0))
        neighbors = [cell.Cell(0, 0, pygame.Vector2(0, 0)),
                     cell.Cell(0, 1, pygame.Vector2(0, 0)),
                     cell.Cell(0, 2, pygame.Vector2(0, 0)),
                     cell.Cell(1, 0, pygame.Vector2(0, 0)),
                     cell.Cell(1, 2, pygame.Vector2(0, 0)),
                     cell.Cell(2, 1, pygame.Vector2(0, 0))]
        dut.link(neighbors)

        # Cells spawn with correct color
        for n in neighbors[:3]:
            n.alive = True
            n.color = friend

        dut.sync()
        dut.update()
        self.assertTrue(dut.alive)
        self.assertEqual(dut.color, friend)

        # Cells convert color when enenmies is exactly 3
        for n in neighbors:
            n.alive = False
            n.color = neutral

        neighbors[0].color = friend
        neighbors[0].alive = True
        neighbors[1].color = friend
        neighbors[1].alive = True
        neighbors[2].color = friend
        neighbors[2].alive = True
        neighbors[3].color = enemy
        neighbors[3].alive = True
        neighbors[4].color = enemy
        neighbors[4].alive = True
        neighbors[5].color = enemy
        neighbors[5].alive = True

        dut.sync()
        dut.update()
        self.assertTrue(dut.alive)
        self.assertEqual(dut.color, enemy)

        # Cells Die when enemies is greater than friends
        dut.color = friend

        for n in neighbors:
            n.color = neutral
            n.alive = False

        neighbors[0].color = friend
        neighbors[0].alive = True
        neighbors[1].color = friend
        neighbors[1].alive = True
        neighbors[2].color = enemy
        neighbors[2].alive = True
        neighbors[3].color = enemy
        neighbors[3].alive = True
        neighbors[4].color = enemy
        neighbors[4].alive = True

        dut.sync()
        dut.update()
        self.assertFalse(dut.alive)
        self.assertEqual(dut.color, neutral)


if __name__ == '__main__':
    unittest.main()
