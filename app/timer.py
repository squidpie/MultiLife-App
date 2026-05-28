import cv2
import numpy
import pygame

class Timer:
    def __init__(self, length_seconds):
        self.length_seconds = length_seconds
        self.timer_count = self.length_seconds
        self.timer = pygame.event.custom_type()
        self.active = False

    def start(self):
        self.timer_count = self.length_seconds
        pygame.time.set_timer(self.timer, 1000)
        self.active = True

    def stop(self):
        self.timer_count = 0
        self._stop()

    def update(self):
        self.timer_count -= 1
        if not self.timer_count:
            self._stop()

    def expired(self):
        return not self.active

    def _stop(self):
        pygame.time.set_timer(self.timer, 0)
        self.active = False


class EndTimer(Timer):
    pass


class SetupTimer(Timer):
    def draw(self, surface):
        if not self.active:
            return

        # Credit to Rabbid76
        # https://stackoverflow.com/questions/67168804/how-to-make-a-circular-countdown-timer-in-pygame
        center = (surface.get_width() * .1 - 20, (surface.get_height() * .30))
        radius = 125
        width = 15
        end_angle = 360 * (self.timer_count / self.length_seconds)
        color = (200, 0, 0)
        arc = numpy.zeros((radius*2+4, radius*2+4, 4), dtype= numpy.uint8)
        arc = cv2.ellipse(arc, (radius + 2, radius + 2), (radius-width//2, radius-width//2), 0, 0, end_angle, (*color, 255), width, lineType=cv2.LINE_AA)
        arc_obj = pygame.image.frombuffer(arc.flatten(), (radius*2+4, radius*2+4), 'RGBA')
        surface.blit(arc_obj, arc_obj.get_rect(center = center), special_flags=pygame.BLEND_PREMULTIPLIED)

        rect = pygame.Rect(pygame.Vector2(surface.get_width() * .01, (surface.get_height() / 6) + 5), (300, 300))
        count = pygame.font.Font(size=200).render(f"{self.timer_count}", 1, "grey20")
        x1, y1 = rect.center
        x2, y2 = count.get_size()
        pos = (x1 - x2 / 2, y1 - y2 / 2)
        surface.blit(count, pos)
