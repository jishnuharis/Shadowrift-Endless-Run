"""
This .py file serves as the entry point of the game
"""

from game import *

slime = Slime(400, -400)

slime_group.add(slime)

if __name__ == "__main__":
    game = Game()
    game.game_loop()
