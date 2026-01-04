import pygame, utils

class Tile:
    def __init__(self, x, y, w, h, layer, type, typeIdentifier):
        self.rect = pygame.Rect(x, y, w, h)
        self.layer = layer
        self.type = type
        self.typeIdentifier = typeIdentifier
        self.timer = 30
        self.cooldown = 0
        self.maxCoolDown = 40
        self.collideable = True
        self.toggleState = False
        self.damaged = False
        
        if self.type == 8 and self.typeIdentifier == 0:
            self.health = 5
        if self.type == 0 and self.typeIdentifier == 1:
            self.collideable = False

    def update(self):
        if not self.timer:
            self.collideable = False
            if self.cooldown <= self.maxCoolDown:
                self.cooldown += 1
            else:
                self.timer = 40
                self.cooldown = 0
                self.collideable = True

    def open(self):
        self.collideable = not self.collideable

    def hit(self):
        self.damaged = True
        self.health -= 1
        if self.health <= 0:
            self.collideable = False

def load_level(filename="maps/map.txt"):
    tiles = {
        'layer_-1': [],
        'layer_0': [],
        'layer_1': []
    }

    current_layer = None

    with open(utils.resource_path(filename), "r") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            if line.startswith("layer_"):
                current_layer = line
                continue

            if current_layer is not None:
                x, y, w, h, layer, type, typeIdentifier = map(int, line.split(","))
                tiles[current_layer].append(Tile(x, y, w, h, layer, type, typeIdentifier))

    return tiles

def save_map(filename, tiles):
    with open(filename, "w") as f:
        for layer_name, tile_list in tiles.items():
            f.write(f"{layer_name}\n")
            for tile in tile_list:
                f.write(f"{tile.rect.x},{tile.rect.y},{tile.rect.w},{tile.rect.h},{tile.layer},{tile.type}, {tile.typeIdentifier}\n")
            f.write("\n")
    print(f"Map saved to {filename}")


class State:
    def __init__(self, stateName):
        self.tiles = load_level(f"maps/{stateName}.txt")
        self.player = False

class StateManager:
    def __init__(self):
        self.states = {}
        self.currentState = None

    def add_state(self, stateName, state):
        self.states[stateName] = state
    
    def load_state(self, stateName):
        state = State(stateName)
        self.add_state(stateName, state)
    
    def set_state(self, stateName):
        self.currentState = stateName