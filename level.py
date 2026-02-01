import pygame, utils, random

class Tile:
    def __init__(self, x, y, w, h, type, typeIdentifier):
        self.rect = pygame.Rect(x, y, w, h)
        self.type = type
        self.typeIdentifier = typeIdentifier

        # This is used for timing blocks
        self.timer = 30
        self.cooldown = 0
        self.maxCoolDown = 40
        self.collideable = True
        self.image_type = False

        # Used for breakable doors or doors in general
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

class BreakalbeDoor(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier):
        super().__init__(x, y, w, h, type, typeIdentifier)

    def hit(self):
        self.damaged = True
        self.health -= 1
        if self.health <= 0:
            self.collideable = False

class Lever(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo):
        super().__init__(x, y, w, h, type, typeIdentifier)

<<<<<<< HEAD
        LeverSpriteSheet = pygame.image.load(utils.resource_path(f'assets/0/7.png')).convert_alpha()
        self.animationsInfo = animationsInfo.copy()
        self.animations = utils.get_sprites(LeverSpriteSheet, self.animationsInfo)
        self.currentAnimation = "idle"
        self.frame = self.animations[self.currentAnimation][0]
        self.frameIndex = 0
        
    def update(self):
        self.frame = self.animations[self.currentAnimation][int(self.frameIndex)]
        info = self.animationsInfo[self.currentAnimation]
=======
        self.animationsInfo = animationsInfo
        self.currentAnimation = "idle"
        self.animations = pygame.image.load(utils.resource_path(f'assets/0/{type}')).convert_alpha()
        self.frameIndex = 0
        self.facingRight = False
    
    def update(self):
        info = self.animationsInfo[self.currentAnimation].copy()
>>>>>>> eafb831666465fc99d4583f40771795ed9e0f176
        frameSpeed = info[2]
        frameCount = info[1]

        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount:
<<<<<<< HEAD
            if self.currentAnimation == "closing":
                self.currentAnimation = "closed"
            self.frameIndex = 0

    def hit(self):
        self.frameIndex = 0
        self.currentAnimation = "closing"
=======
            self.frameIndex = 0
>>>>>>> eafb831666465fc99d4583f40771795ed9e0f176

class NPC(Tile):
    def __init__(self, x, y, w, h, type, animationsInfo):
        super().__init__(x, y, w, h, type, 1)

        NPCSpriteSheet = pygame.image.load(utils.resource_path(f'assets/1/{type}.png')).convert_alpha()

        self.animationsInfo = animationsInfo

        self.animations = utils.get_sprites(NPCSpriteSheet, self.animationsInfo)
        self.currentAnimation = "idle"
        self.frameIndex = 0

        self.gui_size = 2
        self.font = pygame.font.Font(None, 16 * self.gui_size)
        self.text = {
            1: self.font.render("Hello", False, (255,255,255))
        }
        self.textCounter = 0
        self.collideable = False
        self.pfp = None
        self.facingRight = True
        self.scaledpfp = pygame.transform.scale(self.pfp, (64*self.gui_size, 64*self.gui_size))

    def display_text(self, screenWidth, screenHeight):
        ui_stacked_items = {}

        for index, text in self.text.items():
            if index == self.textCounter:
                textRect = text.get_rect()
                backdropWidth = textRect.w + 35
                padding = 48*self.gui_size
                backdrop = pygame.Surface((backdropWidth, (textRect.height * 3)), pygame.SRCALPHA)
                backdrop.fill((0,0,0,100))

                ui_stacked_items[0] = [backdrop, ((screenWidth / 2) - (backdropWidth / 2), (screenHeight - 30) - (textRect.height * 3) - padding)]

                ui_stacked_items[1] = [text, ((screenWidth / 2) - (textRect.width / 2), (screenHeight - 30) - (textRect.height * 2) - padding)]

                ui_stacked_items[2] = [self.scaledpfp, ((screenWidth / 2) - (backdropWidth / 2) - (58*self.gui_size), (screenHeight - 30) - (textRect.height * 3)/2 - (32*self.gui_size) - padding)]

        return ui_stacked_items

    def update(self, surf, camera):
        info = self.animationsInfo[self.currentAnimation].copy()
        frameSpeed = info[2]
        frameCount = info[1]

        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount:
            self.frameIndex = 0
        
        self.draw(surf, camera)

    def draw(self, surf, camera):
        frameList = self.animations[self.currentAnimation]
        frame = frameList[int(self.frameIndex)]

        frame_draw = frame if not self.facingRight else pygame.transform.flip(frame, True, False)

        surf.blit(frame_draw, (self.rect.x - camera[0], self.rect.y - camera[1]))

class ElderToad(NPC):
    def __init__(self, x, y, w, h, type, animationsInfo):
        super().__init__(x, y, w, h, type, animationsInfo)
        self.pfp = pygame.image.load(utils.resource_path("assets/1/1Pfp.png")).convert_alpha()
        self.text = {
            1: self.font.render("Hello Ronoko.", False, (255,255,255)),
            2: self.font.render("This forest decays and withers", False, (255,255,255)),
            3: self.font.render("The village is next..", False, (255,255,255)),
            4: self.font.render("NOW DEPART!", False, (255,255,255))
        }
    
    def update(self, surf, camera):
        info = self.animationsInfo[self.currentAnimation]
        frameSpeed = info[2]
        frameCount = info[1]

        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount:
            if self.currentAnimation == 'blink':
                self.currentAnimation = 'idle'
            self.frameIndex = 0

        if random.randint(0, 500) == 17 and self.currentAnimation != "blink":
            self.currentAnimation = "blink"
        
        self.draw(surf, camera)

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

def load_level(extraTypeInfo, filename="maps/map.txt"):
    tiles = {
        'layer_-1': [],
        'layer_0': [],
        'layer_1': []
    }
    for num in range(9, 31):
        utils.image_types[0].append(num)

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
                if current_layer not in tiles:
                    tiles[current_layer] = []
                x, y, w, h, type, typeIdentifier = map(int, line.split(",")) # - future reference right now this is TempNPC
                
                if (typeIdentifier == 1 and type == 1):
                    tile = ElderToad(x, y, w, h, type, extraTypeInfo[typeIdentifier][type])
                    tile.image_type = True
                    tiles[current_layer].append(tile)
                elif (typeIdentifier == 0 and type == 7):
                    tile = Lever(x, y, w, h, type, typeIdentifier, extraTypeInfo[typeIdentifier][type])
                    tile.image_type = True
                    tiles[current_layer].append(tile)
                else:
                    if type in utils.image_types[typeIdentifier]:
                        tile = Tile(x, y, w, h, type, typeIdentifier)
                        tile.image_type = True
                        tiles[current_layer].append(tile)
                    else:
                        tiles[current_layer].append(Tile(x, y, w, h, type, typeIdentifier))

    return tiles

def save_map(filename, tiles):
    with open(filename, "w") as f:
        for layer in sorted(tiles.keys()):
            tile_list = tiles[layer]

            f.write(f"{layer}\n")
            for tile in tile_list:
                f.write(
                    f"{tile.rect.x},"
                    f"{tile.rect.y},"
                    f"{tile.rect.w},"
                    f"{tile.rect.h},"
                    f"{tile.type},"
                    f"{tile.typeIdentifier}\n"
                )
            f.write("\n")

    print(f"Map saved to {filename}")