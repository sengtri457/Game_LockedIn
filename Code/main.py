import pygame

from game.engine import Game

pygame.init()
pygame.mixer.init()

if __name__ == "__main__":
    game = Game()
    game.run()