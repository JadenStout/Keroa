import pygame, utils, random

'''
Brief explanation of the heirachy of the entire game
At the very top is states, these will hold menus and the actual game
Below states are scenes, these are individual levels of the game
In a scene you will have layers, both static and non-static
in a layer you will have tiles, or npcs
'''

# ---------------------------------------------------------------------------- Basic tile class -------
class Tile:
    def __init__(self, x, y, w, h, type, typeIdentifier, scale=1):
        self.rect = pygame.Rect(x, y, w, h)
        self.type = type
        self.typeIdentifier = typeIdentifier

        # This is used for timing blocks
        self.timer = 30
        self.cooldown = 0
        self.maxCoolDown = 40
        self.collideable = True
        self.image_type = False
        self.static = False
        self.scale = scale
        self.visible = True

        # Used for breakable doors or doors in general
        self.toggleState = False
        self.damaged = False
        
        if self.type == 8 and self.typeIdentifier == 0:
            self.health = 5
        if self.type == 0 and self.typeIdentifier == 1:
            self.collideable = False

    def update(self):
        # this is the code for tiles that have timed collision
        if not self.timer:
            self.collideable = False
            if self.cooldown <= self.maxCoolDown:
                self.cooldown += 1
            else:
                self.timer = 40
                self.cooldown = 0
                self.collideable = True

    # this is a helper function that just makes the block have no collision
    def open(self):
        self.collideable = not self.collideable

# -------------------------------------------------- Door that breaks with hit a certain amount -------
class BreakalbeDoor(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, scale):
        super().__init__(x, y, w, h, type, typeIdentifier, scale)

    # just adds a helper function to the Tile class
    def hit(self):
        self.damaged = True
        self.health -= 1
        if self.health <= 0:
            self.collideable = False

# ------------------------------------------------------------- Opens the last door tile placed -------
class Lever(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo, scale):
        super().__init__(x, y, w, h, type, typeIdentifier, scale=1)

        #This tile is an animated tile later on I will make a AnimatedTile class that holds most information for this class
        LeverSpriteSheet = pygame.image.load(utils.resource_path(f'assets/0/7.png')).convert_alpha()
        self.animationsInfo = animationsInfo.copy()
        self.animations = utils.get_sprites(LeverSpriteSheet, self.animationsInfo)
        self.currentAnimation = "idle"
        self.frame = self.animations[self.currentAnimation][0]
        self.frameIndex = 0
        
    def update(self):
        # just updated the current image of the lever with the frameIndex
        self.frame = self.animations[self.currentAnimation][int(self.frameIndex)]
        info = self.animationsInfo[self.currentAnimation]
        frameSpeed = info[2]
        frameCount = info[1]

        # basically a trigger off animation
        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount: # when the animation is done it does not loop
            if self.currentAnimation == "closing":
                self.currentAnimation = "closed"
            self.frameIndex = 0
    
    # this tile also has a hit helper function
    def hit(self):
        self.frameIndex = 0
        self.currentAnimation = "closing"

# ------------------------------------------------------------- Door -------
class Door(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo, scale):
        super().__init__(x, y, w, h, type, typeIdentifier, scale=1)

        #This tile is an animated tile later on I will make a AnimatedTile class that holds most information for this class
        LeverSpriteSheet = pygame.image.load(utils.resource_path(f'assets/0/6.png')).convert_alpha()
        self.animationsInfo = animationsInfo.copy()
        self.animations = utils.get_sprites(LeverSpriteSheet, self.animationsInfo)
        self.currentAnimation = "idle"
        self.frame = self.animations[self.currentAnimation][0]
        self.frameIndex = 0
        
    def update(self):
        # just updated the current image of the lever with the frameIndex
        self.frame = self.animations[self.currentAnimation][int(self.frameIndex)]
        info = self.animationsInfo[self.currentAnimation]
        frameSpeed = info[2]
        frameCount = info[1]

        # basically a trigger off animation
        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount: # when the animation is done it does not loop
            if self.currentAnimation == "closing":
                self.collideable = not self.collideable
                self.currentAnimation = "closed"
            self.frameIndex = 0
    
    # this is a helper function that just makes the block have no collision
    def open(self):
        self.frameIndex = 0
        self.currentAnimation = "closing"

class Wind(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo, scale, delay):
        super().__init__(x, y, w, h, type, typeIdentifier, scale=1)

        #This tile is an animated tile later on I will make a AnimatedTile class that holds most information for this class
        if self.type == 74:
            windSheet = pygame.image.load(utils.resource_path(f'assets/0/74.png')).convert_alpha()
        elif self.type == 75:
            windSheet = pygame.image.load(utils.resource_path(f'assets/0/75.png')).convert_alpha()
        elif self.type == 76:
            windSheet = pygame.image.load(utils.resource_path(f'assets/0/76.png')).convert_alpha()
        elif self.type == 77:
            windSheet = pygame.image.load(utils.resource_path(f'assets/0/77.png')).convert_alpha()
        
        self.delayAmount = delay
        self.delay = self.delayAmount
        self.animationsInfo = animationsInfo.copy()
        self.animations = utils.get_sprites(windSheet, self.animationsInfo)
        self.currentAnimation = "idle"
        self.frame = self.animations[self.currentAnimation][0]
        self.frameIndex = 0
        
    def update(self):
        # just updated the current image of the lever with the frameIndex
        self.frame = self.animations[self.currentAnimation][int(self.frameIndex)]
        info = self.animationsInfo[self.currentAnimation]
        frameSpeed = info[2]
        frameCount = info[1]
        if self.delay > 0 and self.currentAnimation == "idle":
            self.delay -= 1
        if self.delay == 0:
            self.play()
            self.delay = self.delayAmount

        # basically a trigger off animation
        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount: # when the animation is done it does not loop
            if self.currentAnimation == "playing":
                self.collideable = not self.collideable
                self.currentAnimation = "idle"
            self.frameIndex = 0
    
    # this is a helper function that just makes the block have no collision
    def play(self):
        self.frameIndex = 0
        self.currentAnimation = "playing"

class SectioningDoor(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, scale=1, key=0, level="level0"):
        super().__init__(x, y, w, h, type, typeIdentifier, scale)

        self.key = key
        self.level = level

# ----------------------------------------------------------------------------- Basic npc class -------
class NPC(Tile):
    def __init__(self, x, y, w, h, type, animationsInfo, scale=1):
        super().__init__(x, y, w, h, type, 1, scale=1)
        
        # this class holds all the base functionality for NPCS
        NPCSpriteSheet = pygame.image.load(utils.resource_path(f'assets/1/{type}.png')).convert_alpha()

        # this section is for animation variables
        self.animationsInfo = animationsInfo
        self.animations = utils.get_sprites(NPCSpriteSheet, self.animationsInfo)
        self.currentAnimation = "idle"
        self.frameIndex = 0

        # this section is for the pop up text and display
        self.gui_size = 2
        self.font = pygame.font.Font(None, 16 * self.gui_size)
        self.text = {
            1: self.font.render("Hello", False, (255,255,255))
        }
        self.textCounter = 0
        self.collideable = False
        self.pfp = None
        self.facingRight = True

    # this is a method for displaying text it scales with the resolution
    def display_text(self, screenWidth, screenHeight):
        ui_stacked_items = {}

        for index, text in self.text.items():
            if index == self.textCounter:
                textRect = text.get_rect()
                backdropWidth = textRect.w + 35
                padding = 48*self.gui_size
                backdrop = pygame.Surface((backdropWidth, (textRect.height * 3)), pygame.SRCALPHA)
                backdrop.fill((0,0,0,100))

                ui_stacked_items[0] = [ # holds the backdrop
                    backdrop, ((screenWidth / 2) - (backdropWidth / 2),
                    (screenHeight - 30) - (textRect.height * 3) - padding)
                ]

                ui_stacked_items[1] = [ # places the text
                    text,
                    ((screenWidth / 2) - (textRect.width / 2),
                    (screenHeight - 30) - (textRect.height * 2) - padding)
                ]

                ui_stacked_items[2] = [ # places the pfp on top of it all
                    self.scaledpfp,
                    ((screenWidth / 2) - (backdropWidth / 2) - (58*self.gui_size),
                    (screenHeight - 30) - (textRect.height * 3)/2 - (32*self.gui_size) - padding)
                ]

        return ui_stacked_items
    
    # basic update method used for updating information and drawing
    def update(self, surf, camera): 
        info = self.animationsInfo[self.currentAnimation].copy()
        frameSpeed = info[2]
        frameCount = info[1]

        # updates the current frameIndex
        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount:
            self.frameIndex = 0

        # typically you should keep the update and draw functions seperate
        # but I wanted to decrese obfuscation in other files
        self.draw(surf, camera)

    def draw(self, surf, camera):
        # get the current list of sprite slices of the spritesheet
        frameList = self.animations[self.currentAnimation]
        frame = frameList[int(self.frameIndex)]
        
        # basically transforms the frame to face left or right based on self.facingRight
        frame_draw = frame if not self.facingRight else pygame.transform.flip(frame, True, False)

        # bliting is better then drawing rects which is what I am working on in this project
        surf.blit(frame_draw, (self.rect.x - camera[0], self.rect.y - camera[1]))

# ------------------------------------------------------------------ An istantiated type of NPC -------
class ElderToad(NPC):
    def __init__(self, x, y, w, h, type, animationsInfo, scale=1):
        super().__init__(x, y, w, h, type, animationsInfo, scale=1)

        # this class is instantiated from the NPC class
        self.pfp = pygame.image.load(utils.resource_path("assets/1/1Pfp.png")).convert_alpha()
        self.scaledpfp = pygame.transform.scale(self.pfp, (64*self.gui_size, 64*self.gui_size))

        # each new NPC must have custom text
        self.text = {
            1: self.font.render("Hello Ronoko.", False, (255,255,255)),
            2: self.font.render("This forest decays and withers", False, (255,255,255)),
            3: self.font.render("The village is next..", False, (255,255,255)),
            4: self.font.render("NOW DEPART!", False, (255,255,255))
        }

    def update(self, surf, camera): # created a custom update method due to unique blinking functionality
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

# ----------------------------------------------- Unused class for changing states (not levels) -------
class State: # not currently used in the project
    def __init__(self, stateName):
        self.tiles = load_level(f"maps/{stateName}.txt")
        self.player = False

# ------------------------------------------------------------ Unused class for managing states -------
class StateManager: # not current used in the project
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

# ---------------------------------------------------------- Helper function for loading levels -------
def load_level(extraTypeInfo, types, filename="maps/map.txt"):
    
    # all layer variables
    tiles = {}
    #layer_cache = {} # stores static layers
    current_layer = None

    # opens the current map file
    with open(utils.resource_path(filename), "r") as f:
        # loops through every link
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            # strips each line if it has a layer it will initialize one
            if line.startswith("layer_"):
                current_layer = line
                if current_layer not in tiles:
                    tiles[current_layer] = []
                continue
            
            parts = line.split(",")

            # first 7 are integers
            x, y, w, h, type, typeIdentifier, scale = map(int, parts[:7])

            key = None

            if type == 73 and typeIdentifier == 0:
                key = int(parts[7])  # leave as string
                level = parts[8]
            if type == 74 or type == 75 or type == 76 or type == 77:
                windDelay = int(parts[7])

            if typeIdentifier == 1 and type == 1: # 1, 1 is the ElderToad type and an entity
                tile = ElderToad(x, y, w, h, type, extraTypeInfo[typeIdentifier][type], scale)
                tile.image_type = True

            elif typeIdentifier == 0 and type == 7: # 0, 7 is the Lever type and a block
                tile = Lever(x, y, w, h, type, typeIdentifier, extraTypeInfo[typeIdentifier][type], scale)
                tile.image_type = True

            elif typeIdentifier == 0 and type == 6: # 0, 7 is the Lever type and a block
                tile = Door(x, y, w, h, type, typeIdentifier, extraTypeInfo[typeIdentifier][type], scale)
                tile.image_type = True
            
            elif typeIdentifier == 0 and type == 73: # 0, 7 is the Lever type and a block
                tile = SectioningDoor(x, y, w, h, type, typeIdentifier, scale, key, level)

            elif typeIdentifier == 0 and (type == 74 or type == 75 or type == 76 or type == 77): # 0, 7 is the Lever type and a block
                tile = Wind(x, y, w, h, type, typeIdentifier, extraTypeInfo[typeIdentifier][type], scale, windDelay)
                tile.image_type = True

            else: # any non custom tiles are made below
                tile = Tile(x, y, w, h, type, typeIdentifier, scale)
                tile.image_type = type in utils.image_types[typeIdentifier]
                if typeIdentifier == 1 and type == 0:
                    tile.visible = False

                # if the tile is an image and not animated or not changing it is listed below (the lever and the door etc...)
                #if tile.image_type and tile.typeIdentifier == 0 and tile.type not in (6, 7):
                #    tile.static = True

            tiles[current_layer].append(tile)

    # adds new layers if not previously defined
    #static_tiles = {layer: [] for layer in tiles}
    
    # adds statically defined tiles into the new layers
    for layer in tiles:
        #for tile in tiles[layer]:
            #if tile.static:
                #static_tiles[layer].append(tile)

        # only adds tiles to the tiles list if it is not static (may be changed in future versions)
        tiles[layer] = [t for t in tiles[layer] if not t.static]

    # builds the layer_cache to have a surface and offset (due to tiles being off the map)
    #for layer in static_tiles:
        #if static_tiles[layer]:
            #surf, offset = utils.build_layer_surface(layer, static_tiles, types)
            #layer_cache[layer] = {
                #"surface": surf,
                #"offset": offset
            #}

    return tiles #, layer_cache, static_tiles

# ----------------------------------------------------------- Helper function for saving levels -------
def save_map(filename, tiles): # , static_tiles
    # creates a new map file in the map fodler
    with open(filename, "w") as f:
        # sorts each layer for rendering
        for layer in sorted(tiles.keys()):
            f.write(f"{layer}\n")
            # if the layer is not in the static tiles create a new one
            #if layer not in static_tiles:
                #static_tiles[layer] = []
            # loops through both the static_tiles and the regular tiles because we need to save both
            for tile in tiles[layer]:
                # uploads the tiles attributes to the row
                f.write(
                    f"{tile.rect.x},{tile.rect.y},"
                    f"{tile.rect.w},{tile.rect.h},"
                    f"{tile.type},{tile.typeIdentifier},"
                    f"{tile.scale}"
                )

                if tile.type == 73 and tile.typeIdentifier == 0:
                    f.write(
                        f",{tile.key},{tile.level}\n"
                    )
                if (tile.type == 74 or tile.type == 75 or tile.type == 76 or tile.type == 77) and tile.typeIdentifier == 0:
                    f.write(
                        f",{tile.delay}\n"
                    )
                else:
                    f.write(
                        f"\n"
                    )
                    
            # moves down 1 row
            f.write("\n")