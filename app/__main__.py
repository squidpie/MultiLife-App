import argparse
import asyncio

from main import Main

parser = argparse.ArgumentParser(
    prog="MultiLife",
    description="A multiplayer twitch interactive adaptation of Conway's Game of Life",
    epilog="Thanks for playing")
parser.add_argument("--debug", action="store_true")

asyncio.run(Main(parser.parse_args()).run())
