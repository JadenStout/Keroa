import pygame, os, sys, random
from level import *
from entities import *

image_types = { # this is used for establishing the tiles and their indicies
    0: [6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20,
        21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33,
        34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46,
        47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59,
        60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 74, 75, 76, 77],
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
    def __init__(self, pos, size, color, text, scale, transparent):
        self.x, self.y = pos
        self.w, self.h = size
        self.pos = pos
        self.size = size
        self.color = color
        self.clicking = False
        self.colliding = False
        self.scale = scale
        self.transparent = transparent
        self.selected = False

        # --- Controller delay system ---
        self.controller_disabled = False
        self.controller_disable_timer = 0

        self.font = pygame.font.Font(None, 64)
        self.text = self.font.render(text, True, (255,255,255))

    # ---------------------------------------------------------
    # Call this to disable controller collision for X frames
    # ---------------------------------------------------------
    def disable_controller_collision(self, delay):
        self.controller_disabled = True
        self.controller_disable_timer = delay

    def update(self, surface, draw, controllerBool, controller):
        self.mpos = pygame.mouse.get_pos()
        self.clicking = pygame.mouse.get_just_pressed()
        self.rect = pygame.Rect(self.x, self.y, self.w, self.h)

        # ------------------------------
        # Handle controller delay timer
        # ------------------------------
        if self.controller_disabled:
            self.controller_disable_timer -= 1
            if self.controller_disable_timer <= 0:
                self.controller_disabled = False

        # ------------------------------
        # Mouse Input
        # ------------------------------
        if not controllerBool:
            if self.rect.collidepoint(self.mpos) and self.clicking[0]:
                self.colliding = True
            else:
                self.colliding = False

        # ------------------------------
        # Controller Input
        # ------------------------------
        if controllerBool:
            if not self.controller_disabled:
                pressed = controller.get_button(0)
                if pressed and self.selected:
                    self.colliding = True
                else:
                    self.colliding = False
            else:
                self.colliding = False

        if draw:
            self.render(surface)

    def render_text(self, surface):
        surface.blit(self.text,
            (self.rect.centerx - self.text.get_width()/2,
             self.rect.centery - self.text.get_height()/2))

    def render(self, surface):
        if self.transparent:
            if self.selected:
                start_pos = (
                    self.rect.centerx - self.text.get_width()/2,
                    self.rect.centery - self.text.get_height()/2 + self.text.get_height() + 3
                )

                end_pos = (
                    start_pos[0] + self.text.get_width(),
                    start_pos[1]
                )

                pygame.draw.line(surface, (255,255,255), start_pos, end_pos)

            self.render_text(surface)
        else:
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

class Particle:
    def __init__(self, x, y, vx, vy, size, color, lifetime=None, gravity=0, fade=False):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.size = size
        self.color = color
        self.gravity = gravity
        self.lifetime = lifetime
        self.age = 0
        self.fade = fade

    def update(self, dt):
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.lifetime is not None:
            self.age += dt

    def alive(self):
        if self.lifetime is None:
            return True
        return self.age < self.lifetime

    def draw(self, surface):
        if self.fade and self.lifetime:
            alpha = max(0, 255 * (1 - self.age / self.lifetime))
            s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, int(alpha)), (self.size, self.size), self.size)
            surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))
        else:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.size)

class ParticleEmitter:
    """
    Reusable screen-wide particle emitter.

    config keys:
        spawn_rate: particles per second
        size_range: (min, max)
        speed_x: (min, max)
        speed_y: (min, max)
        color: (r,g,b) or list of colors
        gravity: float
        lifetime: seconds or None
        fade: bool
        spawn_area: pygame.Rect or None (None = full screen)
        wind: (min, max) extra x velocity over time
    """

    def __init__(self, screen_rect, config):
        self.screen_rect = screen_rect
        self.config = config
        self.particles = []
        self.spawn_accum = 0

    def _rand(self, pair):
        return random.uniform(pair[0], pair[1])

    def _get_color(self):
        c = self.config.get("color", (255, 255, 255))
        if isinstance(c, (list, tuple)) and len(c) > 0 and isinstance(c[0], (list, tuple)):
            return random.choice(c)
        return c

    def _spawn_pos(self):
        area = self.config.get("spawn_area")
        if area is None:
            x = random.uniform(self.screen_rect.left, self.screen_rect.right)
            y = random.uniform(self.screen_rect.top, self.screen_rect.top + 5)
        else:
            x = random.uniform(area.left, area.right)
            y = random.uniform(area.top, area.bottom)
        return x, y

    def spawn_one(self):
        x, y = self._spawn_pos()
        vx = self._rand(self.config.get("speed_x", (0, 0)))
        vy = self._rand(self.config.get("speed_y", (50, 100)))
        size = int(self._rand(self.config.get("size_range", (2, 4))))

        p = Particle(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            size=size,
            color=self._get_color(),
            lifetime=self.config.get("lifetime"),
            gravity=self.config.get("gravity", 0),
            fade=self.config.get("fade", False),
        )
        self.particles.append(p)

    def update(self, dt):
        # spawn
        rate = self.config.get("spawn_rate", 0)
        self.spawn_accum += rate * dt
        while self.spawn_accum >= 1:
            self.spawn_one()
            self.spawn_accum -= 1

        wind = self.config.get("wind")

        # update particles
        alive_particles = []
        for p in self.particles:
            if wind:
                p.vx += self._rand(wind) * dt

            p.update(dt)

            # keep if alive and on screen
            if p.alive() and self.screen_rect.collidepoint(p.x, p.y):
                alive_particles.append(p)

        self.particles = alive_particles

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)

class CameraRainEmitter:
    """
    World-space rain that reacts to camera movement.
    - Particles exist in world coordinates.
    - Drawn relative to camera.
    - Despawn if outside horizontal screen bounds.
    """

    def __init__(self, screen_rect, config):
        self.screen_rect = screen_rect
        self.config = config
        self.particles = []
        self.spawn_accum = 0
        self.stopCreating = False

    def _rand(self, pair):
        return random.uniform(pair[0], pair[1])

    def _get_color(self):
        c = self.config.get("color", (255, 255, 255))
        if isinstance(c, (list, tuple)) and len(c) > 0 and isinstance(c[0], (list, tuple)):
            return random.choice(c)
        return c

    def spawn_one(self, camera):
        # Spawn slightly above the camera view
        world_x = random.uniform(camera[0], camera[0] + self.screen_rect.width)
        world_y = camera[1] - 20

        vx = self._rand(self.config.get("speed_x", (0, 0)))
        vy = self._rand(self.config.get("speed_y", (400, 600)))
        size = int(self._rand(self.config.get("size_range", (1, 2))))

        p = Particle(
            x=world_x,
            y=world_y,
            vx=vx,
            vy=vy,
            size=size,
            color=self._get_color(),
            lifetime=self.config.get("lifetime"),
            gravity=self.config.get("gravity", 0),
            fade=self.config.get("fade", False),
        )

        self.particles.append(p)

    def update(self, dt, camera):
        rate = self.config.get("spawn_rate", 0)

        if not self.stopCreating:
            self.spawn_accum += rate * dt

        while self.spawn_accum >= 1 and not self.stopCreating:
            self.spawn_one(camera)
            self.spawn_accum -= 1

        alive_particles = []

        for p in self.particles:
            p.update(dt)

            # Convert to screen space
            screen_x = p.x - camera[0]

            # Despawn if outside horizontal screen bounds
            if (
                p.alive()
                and -50 < screen_x < self.screen_rect.width + 50
                and p.y - camera[1] < self.screen_rect.height + 50
            ):
                alive_particles.append(p)

        self.particles = alive_particles

    def draw(self, surface, camera):
        for p in self.particles:
            screen_x = p.x - camera[0]
            screen_y = p.y - camera[1]
            pygame.draw.circle(surface, p.color, (int(screen_x), int(screen_y)), p.size)

def make_snow(screen_rect):
    return ParticleEmitter(pygame.Rect(screen_rect.x, screen_rect.y-20, screen_rect.w, screen_rect.h + 30), {
        "spawn_rate": 20,
        "size_range": (2, 5),
        "speed_x": (-20, 20),
        "speed_y": (20, 60),
        "color": [(55, 148, 110), (153, 229, 80)],
        "gravity": 5,
        "lifetime": None,
        "fade": False,
        "wind": (-5, 5),
    })

def make_rain(screen_rect):
    return ParticleEmitter(pygame.Rect(screen_rect.x, screen_rect.y-20, screen_rect.w, screen_rect.h + 30), {
        "spawn_rate": 100,
        "size_range": (1, 2),
        "speed_x": (-30, -10),
        "speed_y": (400, 600),
        "color": [(95, 205, 228)],
        "gravity": 0,
        "lifetime": 1,
        "fade": False,
    })

def make_dust(screen_rect):
    return ParticleEmitter(screen_rect, {
        "spawn_rate": 80,
        "size_range": (2, 4),
        "speed_x": (-40, 40),
        "speed_y": (-20, 20),
        "color": [(200, 180, 140), (180, 160, 120)],
        "gravity": 0,
        "lifetime": 3,
        "fade": True,
    })

def make_camera_rain(screen_rect):
    return CameraRainEmitter(screen_rect, {
        "spawn_rate": 80,
        "size_range": (1, 2),
        "speed_x": (-30, -10),
        "speed_y": (400, 600),
        "color": [(95, 205, 228)],
        "gravity": 0,
        "lifetime": 1.5,
        "fade": True,
    })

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
def save_map(filename, tiles):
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