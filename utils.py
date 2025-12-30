import pygame, os, sys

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

def draw_grid(surface, camera, layer_speed):
    cell_size = 64
    grid_cells = 16
    grid_width = grid_cells * cell_size
    grid_height = grid_cells * cell_size

    offset_x = camera[0] * layer_speed
    offset_y = camera[1] * layer_speed

    color = (50, 50, 50) 

    for x in range(0, grid_width + 1, cell_size):
        pygame.draw.line(
            surface,
            color,
            (x - offset_x, 0 - offset_y),
            (x - offset_x, grid_height - offset_y),
            1
        )

    for y in range(0, grid_height + 1, cell_size):
        pygame.draw.line(
            surface,
            color,
            (0 - offset_x, y - offset_y),
            (grid_width - offset_x, y - offset_y),
            1
        )

def test_for_controller():
    joystick_count = pygame.joystick.get_count()
    if joystick_count > 0:
        controller = pygame.joystick.Joystick(0)
        print(f"Controller detected: {controller.get_name()}")
    else:
        print("No controller found.")
        controller = None
    return controller

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)