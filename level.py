import pygame, utils, random
from player import Emitter

'''
Brief explanation of the heirachy of the entire game
At the very top is states, these will hold menus and the actual game
Below states are scenes, these are individual levels of the game
In a scene you will have layers, both static and non-static
in a layer you will have tiles, or npcs
'''

def rand_float_interval(start, end, step):
    count = int((end - start) / step)
    return start + step * random.randint(0, count)

class Cloud:
    def __init__(self, x, y, w, h, image):
        self.x = x
        self. y = y
        self.rect = pygame.Rect(x, y, w, h)
        self.image = image
        self.vel = [0,0]

    def update(self):
        self.rect = pygame.Rect(self.x, self.y, self.rect.w, self.rect.h)
        self.x += self.vel[0]
        self.y += self.vel[1]

    def draw(self, surf, camera):
        surf.blit(self.image, (self.rect.x - camera[0], self.rect.y - camera[1]))

class CloudManager:
    def __init__(self, range, images):
        self.range = range
        self.images = images
        self.cloudCount = 2
        self.clouds = []
        self.maxClouds = 10
        self.rarity = 500
        self.spawn_timer = 0
        self.h_range = [-500, 500]

    def make_cloud(self, surf, player):
        cloudNum = random.randint(0, self.cloudCount)
        cloudImage = self.images[cloudNum]
        cloudDir = random.choice(["left", "right"])

        if cloudDir == "left":
            cloudPos = [player.x -cloudImage.get_width() + self.h_range[0], random.randint(self.range[0], self.range[1])]
            cloudVel = [random.randint(1,3), 0]
        else:
            cloudPos = [player.x + self.h_range[1] + 1, random.randint(self.range[0], self.range[1])]
            cloudVel = [random.randint(1,3), 0]

        cloud = Cloud(cloudPos[0], cloudPos[1], cloudImage.get_width(), cloudImage.get_height(), cloudImage)
        cloud.vel = cloudVel

        self.clouds.append(cloud)

    def update(self, surf, camera, player):

        self.spawn_timer -= 1

        if self.spawn_timer <= 0:
            if len(self.clouds) < self.maxClouds:
                self.make_cloud(surf, player)
            self.spawn_timer = random.randint(30, 120)

        new_clouds = []

        for cloud in self.clouds:
            screen_x = cloud.rect.x

            if cloud.vel[0] > 0 and screen_x >= player.x + 500:
                continue
            if cloud.vel[0] < 0 and screen_x + cloud.rect.width <= player.x - 500:
                continue

            cloud.update()
            cloud.draw(surf, camera)
            new_clouds.append(cloud)

        self.clouds = new_clouds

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

# ------------------------------------------------------------------- classic fall through tile -------
class FallThrough(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo, scale):
        super().__init__(x, y, w, 12, type, typeIdentifier, scale=1)

        #This tile is an animated tile later on I will make a AnimatedTile class that holds most information for this class
        if self.type == 78:
            windSheet = pygame.image.load(utils.resource_path(f'assets/0/78.png')).convert_alpha()
        elif self.type == 79:
            windSheet = pygame.image.load(utils.resource_path(f'assets/0/79.png')).convert_alpha()
        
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

        # basically a trigger off animation
        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount: # when the animation is done it does not loop
            self.frameIndex = 0

        if not self.timer:
            self.fall_through()
            if self.cooldown <= self.maxCoolDown:
                self.cooldown += 1
            else:
                self.timer = 40
                self.cooldown = 0
                self.collideable = True
                self.currentAnimation = "idle"
    
    # this is a helper function that just makes the block have no collision
    def fall_through(self):
        self.frameIndex = 0
        self.currentAnimation = "clear"
        self.collideable = False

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

# ---------------------------------------------------------- Door that teleports between levels -------
class SectioningDoor(Tile): # type - 
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo, scale=1, key=0, level="level0", facingRight=False):
        super().__init__(x, y, w, h, type, typeIdentifier, scale)

        self.key = key
        self.level = level
        self.emitter = Emitter(0.1)
        self.emitter.door_pos = [x, y]
        self.emitter.state = "door"
        self.facingRight = facingRight

        self.frameIndex = 0
        self.currentAnimation = "idle"
        self.animationsInfo = animationsInfo.copy()
        self.animations = utils.get_sprites(pygame.image.load(utils.resource_path(f'assets/0/73.png')).convert_alpha(), self.animationsInfo)
        self.frame = self.animations[self.currentAnimation][0]
    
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
        self.hitAlready = False
        self.collideable = False
        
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

# ---------------------------------------------------------------------------------------- Door -------
class Door(Tile):
    def __init__(self, x, y, w, h, type, typeIdentifier, animationsInfo, scale):
        super().__init__(x, y, w, h, type, typeIdentifier, scale=1)

        #This tile is an animated tile later on I will make a AnimatedTile class that holds most information for this class
        DoorSpriteSheet = pygame.image.load(utils.resource_path(f'assets/0/6.png')).convert_alpha()
        self.animationsInfo = animationsInfo.copy()
        self.animations = utils.get_sprites(DoorSpriteSheet, self.animationsInfo)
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

# ----------------------------------------------------------------------- must've been the wind -------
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

# ----------------------------------------------- Unused class for changing states (not levels) -------
class State: # not currently used in the project
    def __init__(self, stateName):
        self.tiles = utils.load_level(f"maps/{stateName}.txt")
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

# --------------------------------------------------------------------------------------- water -------
class Water:
    def __init__(self, x, y, w, h, points=80):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

        self.points = points
        self.spacing = w / points

        self.heights = [y for _ in range(points)]
        self.velocities = [0 for _ in range(points)]

        self.target_height = y

        # tuning
        self.tension = 0.001 # 0.001
        self.damping = 0.01 #0.01
        self.spread = 0.2 #0.2

    def splash(self, index, velocity):
        if 0 <= index < self.points:
            self.velocities[index] += velocity

    def update(self):
        # spring motion
        for i in range(self.points):
            dy = self.target_height - self.heights[i]
            self.velocities[i] += self.tension * dy
            self.velocities[i] *= (1 - self.damping)
            self.heights[i] += self.velocities[i]

        # wave spreading
        for _ in range(8):
            left_deltas = [0] * self.points
            right_deltas = [0] * self.points

            for i in range(self.points):
                if i > 0:
                    delta = self.spread * (self.heights[i] - self.heights[i - 1])
                    left_deltas[i] = delta
                    self.velocities[i - 1] += delta

                if i < self.points - 1:
                    delta = self.spread * (self.heights[i] - self.heights[i + 1])
                    right_deltas[i] = delta
                    self.velocities[i + 1] += delta

            for i in range(self.points):
                if i > 0:
                    self.heights[i - 1] += left_deltas[i]
                if i < self.points - 1:
                    self.heights[i + 1] += right_deltas[i]

    def draw(self, surf):
        points = []

        # surface points
        for i in range(self.points):
            x = self.x + i * self.spacing
            y = self.heights[i]
            points.append((x, y))

        # bottom corners
        points.append((self.x + self.w, self.y + self.h))
        points.append((self.x, self.y + self.h))

        # water body
        pygame.draw.polygon(surf, (30, 100, 200), points)

        # white surface line
        for i in range(self.points - 1):
            pygame.draw.line(
                surf,
                (255, 255, 255),
                (self.x + i * self.spacing, self.heights[i]),
                (self.x + (i + 1) * self.spacing, self.heights[i + 1]),
                2
            )