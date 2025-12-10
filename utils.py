import pygame

def get_sprites(spritesheet, animations):
    extracted_animations = {}
    frame_height_offset = 0

    for name, (size, frame_count, frame_speed) in animations.items():
        width, height = size
        extracted_animations[name] = []

        for frame in range(frame_count):
            frame_surface = spritesheet.subsurface(
                (frame * width, frame_height_offset, width, height)
            )
            extracted_animations[name].append(frame_surface)

        frame_height_offset += height

    return extracted_animations


class Slider:
    def __init__(self, x, y, spriteSheet):
        self.x = x
        self.y = y
        self.w = 63
        self.h = 28
        self.states = {
            'off': spriteSheet.subsurface((0, 0, 63, 26)),
            'on': spriteSheet.subsurface((63, 0, 63, 26))
        }
        self.state = True

    def update(self, surface):
        self.rect = pygame.Rect(self.x, self.y, self.w, self.h)
        if self.state:
            surface.blit(self.states['on'], self.rect)
        else:
            surface.blit(self.states['off'], self.rect)