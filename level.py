import pygame

class Tile:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)

def load_level():
    tiles = []

    for i in range(20):
        tiles.append(Tile(i * 64, 500, 64, 48))

    return tiles
