import pygame, os, sys

image_types = { # this is used for establishing the tiles and their indicies
    0: [6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
        21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
        31, 32, 33, 34, 35, 36, 37, 38, 39, 40,
        41, 42, 43, 44, 45, 46, 47],
    1: [0, 1]
}

# ---------------------------------------------------- Used for the LevelEditor (just a slider) -------
class Slider:
    def __init__(self, x, y, spriteSheet):
        self.x = x
        self.y = y
        self.w = 63
        self.h = 28
        self.states = { # establishes 2 states for the Slider
            'off': spriteSheet.subsurface((0, 0, 63, 26)),
            'on': spriteSheet.subsurface((63, 0, 63, 26))
        }
        self.state = True

    def update(self, surface):
        # uses pygames Rect for collision
        self.rect = pygame.Rect(self.x, self.y, self.w, self.h)
        if self.state:
            surface.blit(self.states['on'], self.rect)
        else:
            surface.blit(self.states['off'], self.rect)

class Button:
    def __init__(self, pos, size, color, text, scale):
        self.x, self.y = pos
        self.w, self.h = size
        self.pos = pos
        self.size = size
        self.color = color
        self.clicking = False
        self.colliding = False
        self.scale = scale

        self.font = pygame.font.Font(None, 32)
        self.text = self.font.render(text, True, (30,30,35))

    def update(self, surface):
        self.mpos = pygame.mouse.get_pos()
        self.clicking = pygame.mouse.get_just_pressed()
        self.rect = pygame.Rect(self.x, self.y, self.w, self.h)
        
        if self.rect.collidepoint((self.mpos[0], self.mpos[1])) and self.clicking[0]:
            self.colliding = True
        else:
            self.colliding = False

        self.render(surface)

    def render_text(self, surface):
        surface.blit(self.text,
            (self.rect.centerx - self.text.get_width()/2,
            self.rect.centery - self.text.get_height()/2))

    def render(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=10)
        self.render_text(surface)

# --------------------------------------------------- Used for the light aura around the player -------
class light:
    def __init__(self, pos, radius, partitions=5):
        self.pos = list(pos)
        self.radius = radius
        self.partitions = partitions
        self.surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA) # Creates a light surface
        self._build_mask() # Makes a mask from the light surface

    def _build_mask(self):
        self.surface.fill((0, 0, 0, 0))

        # Weight values: center gets most space
        weights = [1, 2, 3, 4, 5, 6, 7, 8, 9]  # big → small
        total = sum(weights)

        current_radius = self.radius

        for i, weight in enumerate(weights):
            # How much of the radius this ring uses
            ring_thickness = int(self.radius * (weight / total))

            alpha = int(255 * (i / (len(weights) - 1)) * 0.45) # Just chooses how light each ring is

            pygame.draw.circle( # Draws a ring using the mask
                self.surface,
                (255, 255, 255, alpha),
                (self.radius, self.radius),
                current_radius
            )

            current_radius -= ring_thickness

    def draw(self, target_surface):
        target_surface.blit( 
            self.surface,
            (self.pos[0] - self.radius, self.pos[1] - self.radius),
            special_flags=pygame.BLEND_RGBA_SUB
        )

# --------------------------------------------------- Used for the alpha layer around the light -------
class darkness:
    def __init__(self, size, alpha=120):
        self.surface = pygame.Surface(size, pygame.SRCALPHA)
        self.alpha = alpha

    def begin(self):
        self.surface.fill((0, 0, 0, self.alpha))

    def apply(self, light: light):
        light.draw(self.surface)

    def end(self, screen):
        screen.blit(self.surface, (0, 0))

# ---------------------------------- (was previously used) to draw the grid of the LevelEditor  -------
def draw_grid(surface, camera, layer_speed):
    cell_size = 64
    grid_cells = 16
    grid_width = grid_cells * cell_size
    grid_height = grid_cells * cell_size

    offset_x = camera[0] * layer_speed
    offset_y = camera[1] * layer_speed

    color = (50, 50, 50) 

    # Creates all of the cols
    for x in range(0, grid_width + 1, cell_size):
        pygame.draw.line(
            surface,
            color,
            (x - offset_x, 0 - offset_y),
            (x - offset_x, grid_height - offset_y),
            1
        )

    # Creates all of the rows
    for y in range(0, grid_height + 1, cell_size):
        pygame.draw.line(
            surface,
            color,
            (0 - offset_x, y - offset_y),
            (grid_width - offset_x, y - offset_y),
            1
        )

# ----------------------------------------- Used to test for if there is a controller connected -------
def test_for_controller():
    joystick_count = pygame.joystick.get_count() # gets the amount of joysticks (controllers) connected
    if joystick_count > 0:
        controller = pygame.joystick.Joystick(0)
        print(f"Controller detected: {controller.get_name()}")
    else:
        print("No controller found.")
        controller = None
    return controller

# ---------------------------- Used to get file locations no matter where the game is installed -------
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# --------------------------------------------- Used to get sprite slices from the spritesheets -------
def get_sprites(spritesheet, animations):
    extracted_animations = {}
    frame_height_offset = 0

    # Loops through all the data for the animation
    for name, (size, frame_count, frame_speed) in animations.items(): # Frame_speed is only mentioned here not used.
        width, height = size
        extracted_animations[name] = []

        for frame in range(frame_count): # Loops for every frame
            frame_surface = spritesheet.subsurface(
                (frame * width, frame_height_offset, width, height)
            )
            extracted_animations[name].append(frame_surface)

        frame_height_offset += height # Moves to the next row

    return extracted_animations

# ---------------------------------------------------- Tests if a tile is on the screen or not  -------
def tile_visible(tile, camera, speed, screen_w, screen_h):
    # Transform tile rect to screen coordinates
    screen_rect = pygame.Rect(
        tile.rect.x - camera[0] * speed,
        tile.rect.y - camera[1] * speed,
        tile.rect.w,
        tile.rect.h
    )
    # Screen rectangle
    screen_rect_area = pygame.Rect(0, 0, screen_w, screen_h)
    # Return True if any part overlaps
    return screen_rect.colliderect(screen_rect_area)

# ---------------------------------------------------------------- Builds static layer surfaces -------
def build_layer_surface(layer_name, tiles, types):
    # Only use static tiles
    layer_tiles = [t for t in tiles[layer_name] if t.static]
    if not layer_tiles:
        return None, (0, 0)

    # Find the bounding box of the tiles
    min_x = min(t.rect.left for t in layer_tiles)
    min_y = min(t.rect.top for t in layer_tiles)
    max_x = max(t.rect.right for t in layer_tiles)
    max_y = max(t.rect.bottom for t in layer_tiles)

    width = max_x - min_x
    height = max_y - min_y

    surf = pygame.Surface((width, height), pygame.SRCALPHA).convert_alpha()

    for tile in layer_tiles:
        img = types[tile.typeIdentifier][tile.type][0]
        surf.blit(img, (tile.rect.x - min_x, tile.rect.y - min_y))

    # Return the surface and the world-space offset
    return surf, (min_x, min_y)

def draw_mouse(realmx, realmy, surface, controller, clicking):
    if controller is None:
        pygame.draw.circle(surface, (255, 255, 255), (realmx, realmy), 8, 1)
        if clicking:
            pygame.draw.circle(surface, (255, 255, 255), (realmx, realmy), 4)