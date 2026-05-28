import pygame
import random

from multiprocessing import Process
from multiprocessing.connection import Listener

from config import SCREEN_WIDTH, SCREEN_HEIGHT
from game import Game
from twitch import twitch_listener, TwitchEventHandler


class Event:
    pos = None
    id = None
    display_name = None


class Main:
    def __init__(self, args):
        self.debug = args.debug
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.game = Game(self)

    async def run(self, _test=False):
        TWITCHMOUSEBUTTONDOWN = pygame.event.custom_type()
        twitch = Process(target=twitch_listener)
        twitch.start()
        address = ('localhost', 6000)
        twitch_int_listener = Listener(address, authkey=b'squid')
        twitch_conn = twitch_int_listener.accept()
        self.game.running = True
        ticks = 0
        while self.game.running:
            if twitch_conn.poll():
                twitch_msg = twitch_conn.recv()
                TwitchEventHandler(twitch_msg).execute(TWITCHMOUSEBUTTONDOWN)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.game.running = False
                if event.type == pygame.MOUSEBUTTONDOWN and event.dict['button'] == 1:
                    self._process_admin_event(event)
                if event.type == self.game.setup_timer.timer:
                    self.game.update_setup_timer()
                if event.type == self.game.end_timer.timer:
                    self.game.update_end_timer()
                if event.type == TWITCHMOUSEBUTTONDOWN:
                    _event = await self._decode_twitch_event(event)
                    self._process_twitch_event(_event)

            self.screen.fill("slategray3")
            self.game.draw()

            ticks += 1
            if ticks >= self.game.speed() and self.game.active:
                self.game.update()
                ticks = 0

            pygame.display.flip()
            self.clock.tick(60)
            if _test:
                self.game.running = False

        twitch_conn.close()
        twitch.terminate()
        twitch.join()
        twitch.close()
        pygame.quit()

    async def _decode_twitch_event(self, event):
        twitch_event = event.dict['data']
        _event = Event()
        _event.pos = pygame.Vector2(self.screen.get_width() * twitch_event.data.event_data.percentX,
                                    self.screen.get_height() * twitch_event.data.event_data.percentY)
        _event.id = twitch_event.data.user.opaqueId
        try:
            display_name = getattr(twitch_event.data.user, "display_name")
        except AttributeError:
            display_name = "Anonymous"
        _event.display_name = display_name
        return _event

    def _process_admin_event(self, event):
        pos = event.dict['pos']
        if self.debug:
            keys = list(self.game.players().keys())
            key = keys[random.randint(0, len(keys) - 1)] if len(keys) > 0 else ""
        else:
            key = "DEADBEEF"

        if self.game.board.rect.collidepoint(pos) and key in self.game.players().keys():
            self.game.board.at(pos).toggle(self.game.players()[key])
        elif self.game.ui.collidepoint(pos):
            _event = Event()
            _event.pos = pos
            _event.id = "DEADBEEF" if not self.debug else random.randint(0, 100)
            _event.display_name = "Squidpie_Meowface"
            self.game.ui.interact(_event, admin=True)
        elif self.game.scoreboard.collidepoint(pos):
            _event = Event()
            _event.pos = pos
            self.game.scoreboard.interact(_event, admin=True)

    def _process_twitch_event(self, event):
        if self.game.board.rect.collidepoint(event.pos) and event.id in self.game.players().keys():
            self.game.board.at(event.pos).toggle(self.game.players()[event.id])
        if self.game.ui.collidepoint(event.pos):
            self.game.ui.interact(event)


if __name__ == "__main__":
    print("Usage: python ./app")
