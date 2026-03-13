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