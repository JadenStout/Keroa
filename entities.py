from level import Tile
import pygame, utils, random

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
        self.layer = 0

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
        self.facingRight = False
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

class SunflowerGaurd(NPC):
    def __init__(self, x, y, w, h, type, animationsInfo, scale=1):
        super().__init__(x, y, w, h, type, animationsInfo, scale=1)

        # this class is instantiated from the NPC class
        self.text = {
            1: self.font.render("Hello Ronoko.", False, (255,255,255)),
            2: self.font.render("Welcome to Wymere", False, (255,255,255)),
            3: self.font.render("You may not enter!", False, (255,255,255)),
        }

        self.facingRight = False

    def update(self, surf, camera): # created a custom update method due to unique blinking functionality
        info = self.animationsInfo[self.currentAnimation]
        frameSpeed = info[2]
        frameCount = info[1]

        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount:
            self.frameIndex = 0

        self.draw(surf, camera)

# ------------------------------------------------------------------ An istantiated type of NPC -------
class Pig(NPC):
    def __init__(self, x, y, w, h, type, animationsInfo, scale=1):
        super().__init__(x, y, w, h, type, animationsInfo, scale=1)
        self.health = 1

        self.velocity = pygame.Vector2(0, 0)
        self.speed = 250
        self.gravity = 2000
        self.ground_tile = None
        self.on_ground = False
        self.chargingTimer = 0
        self.range = 200
        self.dead = False
    
    def mechanics(self, player):
        facingEachOther = ((self.rect.x > player.rect.x) and not self.facingRight) or ((self.rect.x < player.rect.x) and self.facingRight)
        rangeRect = pygame.rect.Rect(self.rect.x - self.range, self.rect.bottom - 64, self.rect.right + self.range, self.rect.bottom)
        if facingEachOther and rangeRect.colliderect(player.rect):
            if self.dead != True:
                self.chargingTimer = 80

    def set_animation(self, name):
        if self.currentAnimation != name:
            self.currentAnimation = name
            self.frameIndex = 0

    def update(self, dt, surf, camera, tiles): # created a custom update method due to unique blinking functionality
        info = self.animationsInfo[self.currentAnimation]
        frameSpeed = info[2]
        frameCount = info[1]

        if self.chargingTimer > 0:
            self.chargingTimer -= 1
            if self.facingRight:
                self.velocity.x = self.speed
            if not self.facingRight:
                self.velocity.x = -self.speed
        elif self.chargingTimer == 0:
            if self.dead:
                self.velocity.x *= 0.3
            else:
                self.velocity.x = 0

        # --- handle death ---
        if self.health == 0:
            self.chargingTimer = 0
            if self.dead == False:
                self.set_animation("dying")
                self.dead = True

        # --- normal state changes ---
        elif self.chargingTimer > 0:
            self.set_animation("charging")

        else:
            self.set_animation("idle")

        self.frameIndex += frameSpeed

        if self.frameIndex >= frameCount:
            if self.currentAnimation == "dying":
                self.set_animation("dead")
            else:
                self.frameIndex = 0

        self.velocity.y += self.gravity * dt
        if self.velocity.y > 2000:
            self.velocity.y = 2000

        self.move(dt, tiles)

        if self.on_ground and self.ground_tile != None:
            if tiles['layer_0'][self.ground_tile].type == 5:
                tiles['layer_0'][self.ground_tile].timer -= 1

                if tiles['layer_0'][self.ground_tile].timer <= 0:
                    self.on_ground = False
                    self.ground_tile = None
        
        self.draw(surf, camera)

    def move(self, dt, tiles):
        self.rect.x += self.velocity.x * dt

        for tile in tiles[f'layer_{self.layer}']:
            if not tile.collideable:
                continue
            if self.rect.colliderect(tile.rect):
                if self.velocity.x > 0:
                    self.rect.right = tile.rect.left
                elif self.velocity.x < 0:
                    self.rect.left = tile.rect.right
                self.rect.x = self.rect.x

        self.rect.y += self.velocity.y * dt
        self.on_ground = False

        for num, tile in enumerate(tiles[f'layer_{self.layer}']):
            if not tile.collideable:
                continue

            if self.rect.colliderect(tile.rect):
                if self.velocity.y > 0:  # falling
                    self.rect.bottom = tile.rect.top
                    self.rect.y = self.rect.y
                    self.velocity.y = 0
                    self.on_ground = True
                    self.ground_tile = num

                elif self.velocity.y < 0: 
                    self.rect.top = tile.rect.bottom
                    self.rect.y = self.rect.y
                    self.velocity.y = 0

        if not self.on_ground:
            for num, tile in enumerate(tiles[f'layer_{self.layer}']):
                if not tile.collideable:
                    continue

                if (self.rect.bottom >= tile.rect.top - 2 and
                    self.rect.bottom <= tile.rect.top + 2 and
                    self.rect.right > tile.rect.left + 2 and
                    self.rect.left < tile.rect.right - 2):

                    self.on_ground = True
                    self.rect.bottom = tile.rect.top
                    self.rect.y = self.rect.y
                    self.velocity.y = 0
                    self.ground_tile = num
                    break