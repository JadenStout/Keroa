import pygame

class Tile:
    def __init__(self, x, y, w, h, layer):
        self.rect = pygame.Rect(x, y, w, h)
        self.layer = layer

def load_level():
    tiles = {
        'layer_-1': [],
        'layer_0': [],
        'layer_1': []
    }

    for i in range(5):
        tiles['layer_-1'].append(Tile(i * 64*6, 200, 64*3, 500, -1))

    for i in range(20):
        tiles['layer_0'].append(Tile(i * 64, 500, 64, 48, 0))

    for i in range(10):
        tiles['layer_1'].append(Tile(i * 128, 250, 64, 300, 1))

    return tiles
