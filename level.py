import pygame

class Tile:
    def __init__(self, x, y, w, h, type, chunckSize):
        self.x = x
        self.y = y
        self.width = w
        self.height = h
        self.type = type

        self.chunck_pos = [int(self.x // chunckSize), int(self.y // chunckSize)]


def addTileToChunckMap(tile, chunckMap):
    if f'{tile.chunck_pos[0]} : {tile.chunck_pos[1]}' in chunckMap:
        chunckMap[f'{tile.chunck_pos[0]} : {tile.chunck_pos[1]}'].append(tile)
    else:
        chunckMap[f'{tile.chunck_pos[0]} : {tile.chunck_pos[1]}'] = [tile]
    return chunckMap