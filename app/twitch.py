import json
import pygame
import os

from collections import namedtuple
from websockets.sync.client import connect
from multiprocessing.connection import Client

token = os.environ.get('MULTILIFE_CLIENT_TOKEN')

class TwitchEvent:
    pass

class TwitchEventHandler:
    def __init__(self, event):
        self.__decode(event)

    def __decode(self, _event):
        self.data = json.loads(_event, object_hook=twitch_json_decoder)

    def execute(self, pygame_event):
        local_event = pygame.event.Event(pygame_event, data=self.data)
        pygame.event.post(local_event)


def twitch_json_decoder(twitch_dict):
    return namedtuple('TwitchEvent', twitch_dict.keys())(*twitch_dict.values())


def twitch_listener():
    if not token:
        print('ERROR: ** Environment Not Configured **')
        global token
        token = ''
    address = ('localhost', 6000)
    int_conn = Client(address, authkey=b'squid')
    header = {'Authorization': f'BEARER {str(token)}'}
    uri = 'wss://ws.passthrough.squidpie.ink/client'
    with connect(uri,additional_headers=header) as websocket:
        print('TWITCH CONNECTED')
        for message in websocket:
            int_conn.send(message)

    int_conn.close()
