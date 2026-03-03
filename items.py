import pygame
import utils

'''
item info = [
    name,
    animations,
    offset,
]
'''

class Item:
    def __init__(self, itemInfo, pos, size, spriteSheet, controller):
        self.name = itemInfo[0]
        self.animationInfo = itemInfo[1]
        self.animations = utils.get_sprites(spriteSheet, itemInfo[1])
        self.offset = itemInfo[2]
        self.count = 0
        self.frameIndex = 0
        self.currentAnimation = 0
        self.pos = pos
        self.size = size
        self.inInventory = False
        self.iconPos = [0,0]
        self.flipped = False

        self.inRange = False
        self.font = pygame.font.Font(None, 20)
        self.controller = controller
        self.rangeRect = pygame.rect.Rect(self.pos[0] - 100, self.pos[1] - 100, self.size[0] + 200, self.size[1] + 200)
        self.text = {
            "pickupKeyboard": self.font.render("E to Pickup", True, (0,0,0), (255,255,255)),
            "pickupController": self.font.render("B to Pickup", True, (0,0,0), (255,255,255))  
        }

    def update_animation(self):
        frameSpeed = self.animationInfo[self.currentAnimation][2]
        frameCount = self.animationInfo[self.currentAnimation][1]

        self.frameIndex += frameSpeed
        if self.frameIndex >= frameCount:
            self.frameIndex = 0

    def update(self):
        self.rangeRect = pygame.rect.Rect(self.pos[0] - 100, self.pos[1] - 100, self.size[0] + 200, self.size[1] + 200)
        self.update_animation()

    def render(self, surf, camera, flipped):
        ui_stacked_items = {}
        frameList = self.animations[self.currentAnimation]
        frame = frameList[int(self.frameIndex)]

        frameDraw = frame if not flipped else pygame.transform.flip(frame, True, False)

        surf.blit(frameDraw, (self.pos[0] - camera[0],self.pos[1] - camera[1]))
        if self.inRange:
            if self.controller != None:
                ui_stacked_items[0] = [self.text["pickupController"], (self.pos[0] - frame.get_width()//2 - camera[0], self.pos[1] - 30 - camera[1])]
            else:
                ui_stacked_items[0] = [self.text["pickupKeyboard"], (self.pos[0] - frame.get_width()//2 - camera[0], self.pos[1] - 30 - camera[1])]
        return ui_stacked_items

    def renderIcon(self, surf, camera):
        surf.blit(self.animations["icon"][0], (self.iconPos[0] - camera[0], self.iconPos[1] - camera[1]))

    def renderEquipped(self, surf, camera):
        frame = self.animations[1][0].copy()
        frame_draw = frame if not self.flipped else pygame.transform.flip(frame, True, False)
        surf.blit(frame_draw, (self.pos[0] - camera[0], self.pos[1] - camera[1]))
        return {}

class Barrel(Item):
    def __init__(self, itemInfo, pos, size, spriteSheet, controller):
        super().__init__(itemInfo, pos, size, spriteSheet, controller)

        self.popupDisplayTimer = 150
        self.level = 3
        self.text["popupController"] = self.font.render("X to Refill", True, (0,0,0), (255,255,255))
        self.text["popupKeyboard"] = self.font.render("Q to Refill", True, (0,0,0), (255,255,255))
        self.rainPerLevel = 300

    def update(self, rainTimer):
        self.rangeRect = pygame.rect.Rect(self.pos[0] - 100, self.pos[1] - 100, self.size[0] + 200, self.size[1] + 200)
        self.update_animation()
        if rainTimer > 0 and self.level != 3:
            rainLevels = min(rainTimer / self.rainPerLevel, 3 - self.level)
            self.level += int(rainLevels)

    def set_display_level(self, level):
        if level in [0, 1, 2, 3]:
            self.currentAnimation = self.level

    def renderEquipped(self, surf, camera):
        ui_stacked_items = {}
        if self.popupDisplayTimer > 0:
            self.popupDisplayTimer -= 1
         
        surf.blit(self.animations[self.level][0], (self.pos[0] - camera[0], self.pos[1] - camera[1]))
        if self.popupDisplayTimer > 0:
            if self.controller != None:
                ui_stacked_items[0] = [self.text["popupController"], (self.pos[0] - self.animations[self.level][0].get_width()//2 - camera[0], self.pos[1] - 30 - camera[1])]
            else:
                ui_stacked_items[0] = [self.text["popupKeyboard"], (self.pos[0] - self.animations[self.level][0].get_width()//2 - camera[0], self.pos[1] - 30 - camera[1])]

        return ui_stacked_items