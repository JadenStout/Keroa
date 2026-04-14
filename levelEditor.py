import pygame, sys, utils, random, os, math
from player import *
from items import Barrel, Item

pygame.init()

# ------------------------------------------------------------------- Controller Initialization -------
pygame.joystick.init()
controller = utils.test_for_controller()

# -------------------------------------------------------------------- all window control stuff -------
resolutions = {
    "1080x640": (1080, 640),
    "1280x720": (1280, 720),
    "1600x900": (1600, 900),
    "1920x1080": (1920, 1080),
}

currentResolution = "1080x640"
screenWidth, screenHeight = resolutions[currentResolution]
gameWidth  = resolutions[currentResolution][0]
gameHeight = resolutions[currentResolution][1]
scaleX = screenWidth  / gameWidth
scaleY = screenHeight / gameHeight

# --------------------------------------------------------------------- basic window properties -------
window = pygame.display.set_mode((screenWidth, screenHeight))
gameSurface = pygame.Surface((gameWidth, gameHeight))
pygame.display.set_caption("Collision Test")
clock = pygame.time.Clock()
running = True

# ----------------------------------------------------------------------- mouse event variables -------
pygame.mouse.set_visible(False)
clicking = False

# ------------------------------------------------------------------------- text initialization -------
debugFont = pygame.font.Font(None, 32)
debugHeader = debugFont.render('-Debug-', False, (255,255,255))
layerHeader = debugFont.render('-FocusLayer-', False, (255,255,255))
onGridToOffGridHeader = debugFont.render('-OnGrid-', False, (255,255,255))
blocksToEntityHeader = debugFont.render('-Entities | Blocks-', False, (255,255,255))
layerToTileHeader = debugFont.render('-Tile | Layer-', False, (255,255,255))

sounds = {
    "grass_walk": [
        pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_walk/0.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_walk/1.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_walk/2.wav")),
    ],
    "jump": [
        pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/0.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/1.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/2.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/3.wav")),
    ],
    "wall_jump": [
        pygame.mixer.Sound(utils.resource_path("assets/sounds/wall_jump/0.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/wall_jump/1.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/wall_jump/2.wav")),
        pygame.mixer.Sound(utils.resource_path("assets/sounds/wall_jump/3.wav")),
    ],
    "landing": [
        pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_land_hard/0.wav"))
    ],
    "spawn": [
        pygame.mixer.Sound(utils.resource_path("assets/sounds/spawn_sound/0.wav"))
    ],
    "pick_up": [
        pygame.mixer.Sound(utils.resource_path("assets/sounds/pick_up/0.wav"))
    ]
}

# ---------------------------------------------------------------------------- player variables -------
playerSpriteSheet = pygame.image.load('assets/Player.png').convert_alpha()
healthSheet = pygame.image.load(utils.resource_path('assets/Heart.png')).convert_alpha()
player = Player((200, 200), (64, 64), playerSpriteSheet, healthSheet, [screenWidth, screenHeight], sounds)
player.debug = True
playerSpawnPoint = [0,0]

# -------------------------------------------------------- slider and other on screen UI things -------
sliderSpriteSheet = pygame.image.load('assets/Slider.png').convert_alpha()
debugSlider = utils.Slider(20, 50, sliderSpriteSheet)
focusLayerSlider = utils.Slider(20, 106, sliderSpriteSheet)
onGridToOffGridSlider = utils.Slider(20, 162, sliderSpriteSheet)
blocksToEntitySlider = utils.Slider(20, 220, sliderSpriteSheet)
layerToTileSlider = utils.Slider(20, 220+58, sliderSpriteSheet)

# --------------------------------------------------------------------------------- map loading -------
mapFolder = "maps"
current_map_index = int(input("Enter your map number: "))
map_files = [f for f in os.listdir(mapFolder) if f.endswith(".txt")]

# -------------------------------------------------------------------------------------- camera -------
camera = [0, 0]

# ----------------------------------------------------------------------------- tiles and layers ------
layer = 0
layerToTile = False
current_tile = []
selected_tile = None
image_type = False
flip = False

layer_cache = {}

# - type[0] iden, type[1] actual tile -
type = [0, 0]

tiles = {
    'layer_-1': [],
    'layer_0': [],
    'layer_1': []
}

static_tiles = {}

layer_speeds = {
    -7: 0,
    -6: 1.0,
    -5: 1.0,
    -4: 1.0,
    -3: 1.0,
    -2: 1.0,
    -1: 1.0,
    0: 1.0,
    1: 1.0,
    2: 1.0,
    3: 1.35,
}

extraTypeInfo = {
    0: {
        6: {
            "idle": [[64, 128], 1, 0.12],
            "closing": [[64, 128], 16, 0.2],
            "closed": [[64, 128], 1, 0.12]
        },
        7: {
            "idle": [[64, 64], 1, 0.12],
            "closing": [[64, 64], 10, 0.2],
            "closed": [[64, 64], 1, 0.12]
        },
        73: {
            "idle": [[64, 128], 1, 0.12]
        },
        74: {
            "playing": [[64, 64], 14, 0.12],
            "idle": [[64, 64], 1, 0.2],
        },
        75: {
            "playing": [[64, 64], 14, 0.12],
            "idle": [[64, 64], 1, 0.2],
        },
        76: {
            "playing": [[64, 64], 13, 0.12],
            "idle": [[64, 64], 1, 0.2],
        },
        77: {
            "playing": [[64, 64], 13, 0.12],
            "idle": [[64, 64], 1, 0.2],
        },
        78: {
            "idle": [[64, 64], 1, 0.12],
            "clear": [[64, 64], 1, 0.2],
        },
        79: {
            "idle": [[64, 64], 1, 0.12],
            "clear": [[64, 64], 1, 0.2],
        },
    },
    1: {
        0: {
            "idle": [[128, 128], 1, 0.12],
        },
        1: {
            "idle": [[97, 92], 1, 0.12],
            "blink": [[97, 92], 4, 0.12]
        },
        2: {
            "idle": [[67, 53], 1, 0.12],
            "charging": [[67, 53], 7, 0.12],
            "dying": [[67, 53], 5, 0.12],
            "dead": [[67, 53], 5, 0.12],
        },
        3: {
            "idle": [[64, 128], 1, 0.12],
        },
    }
}

types = {
    0: { # - Blocks -
        0: (0,0,0),
        1: (50, 50, 50),
        2: (60, 60, 60),
        3: (150, 20, 20),
        4: (20, 20, 150),
        5: (78, 185, 101),
        6: [pygame.image.load(utils.resource_path('assets/0/6.png')).convert_alpha().subsurface((0, 0, 64, 128))],
        7: [pygame.image.load(utils.resource_path('assets/0/7.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        8: (34, 32, 52),
        72: (22, 20, 40),
        73: [pygame.image.load(utils.resource_path('assets/0/73.png')).convert_alpha()],
        74: [pygame.image.load(utils.resource_path('assets/0/74.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        75: [pygame.image.load(utils.resource_path('assets/0/75.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        76: [pygame.image.load(utils.resource_path('assets/0/76.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        77: [pygame.image.load(utils.resource_path('assets/0/77.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        78: [pygame.image.load(utils.resource_path('assets/0/78.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        79: [pygame.image.load(utils.resource_path('assets/0/79.png')).convert_alpha().subsurface((0, 0, 64, 64))],
    },
    1: { # - Entities -
        0: [pygame.image.load(utils.resource_path('assets/1/0.png')).convert_alpha()],
        # gets the first image from the entities animation
        1: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/1.png')).convert_alpha(), extraTypeInfo[1][1])["idle"][0]],
        2: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/2.png')).convert_alpha(), extraTypeInfo[1][2])["idle"][0]],
        3: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/3.png')).convert_alpha(), extraTypeInfo[1][3])["idle"][0]],
    }
}

for num in range(9, 72):
    if num not in [42, 43, 44, 45, 46, 47, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62]:
        types[0][num] = [pygame.image.load(utils.resource_path('assets/0/'+ str(num) + '.png')).convert_alpha()]
        if num == 48:
            extraTypeInfo[0][num] = {"idle": [[462, 597], 1, 0.12]}
        elif num == 49:
            extraTypeInfo[0][num] = {"idle": [[694, 440], 1, 0.12]}
        elif num == 50:
            extraTypeInfo[0][num] = {"idle": [[1050, 588], 1, 0.12]}
        else:
            extraTypeInfo[0][num] = {"idle": [[64, 64], 1, 0.12]}
            
for num in range(80, 83):
    types[0][num] = [pygame.image.load(utils.resource_path('assets/0/'+ str(num) + '.png')).convert_alpha()]
    extraTypeInfo[0][num] = {"idle": [[64, 64], 1, 0.12]}

# --------------------------------------------------- used in general to get the mouse position -------
def get_game_mouse_pos():
    mx, my = pygame.mouse.get_pos()
    return mx / scaleX, my / scaleY

# ----------------------------------------------------------- draws the regular tile rectangles -------
def draw_tile_rect(tile, speed):
    pygame.draw.rect( 
        gameSurface,
        types[tile.typeIdentifier][tile.type],
        (
            tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed,
            tile.rect.w,
            tile.rect.h
        )
    )

# --------------------------------------- draws the tiles that are images instead of rectangles -------
def draw_image_rect(tile, speed):
    if (tile.type == 1 and tile.typeIdentifier == 1):
        tile.update(gameSurface, camera)
        tile.display_text(screenWidth, screenHeight)
    elif (tile.type == 2 and tile.typeIdentifier == 1):
        tile.update(dt, gameSurface, camera, tiles)
    elif (tile.type == 3 and tile.typeIdentifier == 1):
        tile.update(gameSurface, camera)
        tile.display_text(screenWidth, screenHeight)
    elif (tile.type == 7 and tile.typeIdentifier == 0):
        tile.update()
        gameSurface.blit(tile.frame,
            (tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed))
    elif (tile.type == 6 and tile.typeIdentifier == 0):
            tile.update()
            gameSurface.blit(tile.frame,
                (tile.rect.x - camera[0] * speed,
                tile.rect.y - camera[1] * speed))
    elif (tile.type == 73 and tile.typeIdentifier == 0):
            tile.update(gameSurface, camera)
    elif ((tile.type == 78 or tile.type == 79) and tile.typeIdentifier == 0):
            tile.update()
            gameSurface.blit(tile.frame,
                (tile.rect.x - camera[0] * speed,
                tile.rect.y - camera[1] * speed))
    elif ((tile.type == 74 or tile.type == 75 or tile.type == 76 or tile.type == 77) and tile.typeIdentifier == 0):
            tile.update()
            gameSurface.blit(tile.frame,
                (tile.rect.x - camera[0] * speed,
                tile.rect.y - camera[1] * speed))
    else:
        gameSurface.blit(types[tile.typeIdentifier][tile.type][0],
            (tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed))

# --------------------------------------- renders the outline you get when you are in rect mode -------
def render_selections():
    if len(current_tile) == 1:
        x1, y1 = current_tile[0]
        x2 = ((mx + camera[0] * layer_speeds[layer]) // 64) * 64
        y2 = ((my + camera[1] * layer_speeds[layer]) // 64) * 64

        left, top = min(x1, x2), min(y1, y2)
        w = abs(x2 - x1) + 64
        h = abs(y2 - y1) + 64
        
        pygame.draw.rect(
            gameSurface,
            (255, 255, 255),
            (left - camera[0] * layer_speeds[layer],
             top  - camera[1] * layer_speeds[layer],
             w, h),
            2
        )

    if len(current_tile) == 0:
        if layer not in layer_speeds: # ---------------------------------------------------------------------- Changed this to account for layers
            layer_speeds[layer] = 1

        if onGridToOffGridSlider.state:
            left = (((mx + camera[0] * layer_speeds[layer]) // 64) * 64)
            top = (((my + camera[1] * layer_speeds[layer]) // 64) * 64)
            if type[1] in utils.image_types[type[0]]:
                gameSurface.blit(types[type[0]][type[1]][0], (left - camera[0] * layer_speeds[layer], top  - camera[1] * layer_speeds[layer]))
            else:
                pygame.draw.rect(
                    gameSurface,
                    types[type[0]][type[1]],
                    (
                        left - camera[0] * layer_speeds[layer],
                        top  - camera[1] * layer_speeds[layer],
                        64, 64
                    )
                )
        else:
            gameSurface.blit(types[type[0]][type[1]][0], ((mx + camera[0] * layer_speeds[layer] - camera[0]), (my + camera[1] * layer_speeds[layer]) - camera[1]))

    if selected_tile:
        layer_index, tile = selected_tile
        speed = layer_speeds[layer_index]
        pygame.draw.rect(
            gameSurface,
            (0, 0, 0),
            (
                tile.rect.x - camera[0] * speed,
                tile.rect.y - camera[1] * speed,
                tile.rect.w,
                tile.rect.h
            ),
            5
        )

# -------------------------------------------------- handles tile events especially for specific tiles with functionality
def handle_specific_tiles(layer_name, num, tile, speed):
    if layer_name == 'layer_0': # -- collision tiles --
        if (tile.type == 5 and tile.typeIdentifier == 0): # ------------------------------------------------- Timed Tile
            tile.update()
        if (tile.type == 1 and tile.typeIdentifier == 1): # ------------------------------------------------- Elder Toad
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.textCounter += 1
        if (tile.type == 3 and tile.typeIdentifier == 1): # ------------------------------------------------- Elder Toad
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.textCounter += 1
        if (tile.type == 7 and tile.typeIdentifier == 0) and player.on_ground: # --------------------------------- Lever
            if player.attackRect and player.attackRect.colliderect(tile.rect) and tile.currentAnimation != "closed":
                tile.hit()
                tiles['layer_0'][num-1].open()
        if (tile.type == 8 and tile.typeIdentifier == 0): # --------------------------------------------- Breakable Door
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.hit()

def handle_specific_tile_grahics(tile, speed):
    if (tile.type == 8 and tile.typeIdentifier == 0) and (tile.damaged or tile.health <= 0): # - Breakable Door when Hit
        pygame.draw.rect( 
            gameSurface,
            (255,255,255),
            (
                tile.rect.x - camera[0] * speed,
                tile.rect.y - camera[1] * speed,
                tile.rect.w,
                tile.rect.h
            )
        )
        tile.damaged = False
    else:
        if tile.image_type:
            draw_image_rect(tile, speed)
            return
        draw_tile_rect(tile, speed)

# ------------------------------------------------------------------------------ handle sliders -------
def slider_collision(mx, my):
    if debugSlider.rect.collidepoint((mx, my)):
        debugSlider.state = not debugSlider.state

    if focusLayerSlider.rect.collidepoint((mx, my)):
        focusLayerSlider.state = not focusLayerSlider.state

    if onGridToOffGridSlider.rect.collidepoint((mx, my)):
        onGridToOffGridSlider.state = not onGridToOffGridSlider.state

    if layerToTileSlider.rect.collidepoint((mx, my)):
        layerToTileSlider.state = not layerToTileSlider.state

    if blocksToEntitySlider.rect.collidepoint((mx, my)):
        blocksToEntitySlider.state = not blocksToEntitySlider.state
        if blocksToEntitySlider.state:
            type[1] = 0
            type[0] = 0
        else:
            type[1] = 0
            type[0] = 1

# ---------------------------- handles performance by combining static objects into a solid one -------
def render_static_layer(layer_name, speed):
    if layer_name in layer_cache:
        surf = layer_cache[layer_name]["surface"]
        offset = layer_cache[layer_name]["offset"]

        gameSurface.blit(surf,
            (offset[0] -camera[0] * speed,
            offset[1] -camera[1] * speed))

# --------- deciphers whether to use rect tiles or image tiles -------
def handle_tile_graphics():
    # sort layers numerically (VERY important)
    sorted_layers = sorted(
        tiles.keys(),
        key=lambda l: int(l.split("_")[1])
    )

    for layer_name in sorted_layers:
        layer_index = int(layer_name.split("_")[1])
        speed = layer_speeds[layer_index]
        tiles_list = tiles[layer_name]

        # --- draw static cached layer first ---
        #render_static_layer(layer_name, speed)

        # --- draw dynamic tiles ---
        for num, tile in enumerate(tiles_list):
            if not utils.tile_visible(tile, camera, speed, gameWidth, gameHeight):
                continue

            handle_specific_tiles(layer_name, num, tile, speed)
            handle_specific_tile_grahics(tile, speed)

        # --- draw player exactly at layer 0 ---
        if layer_index == 0:
            player.draw(gameSurface, camera, controller)

# ------------------------------------------------------------------- handles all text graphics -------
def render_text():
    layerBody = debugFont.render('layer: ' + str(layer), True, (255,255,255))
    tileBody = debugFont.render('Tile: ' + str(type), True, (255,255,255))
    debugSlider.update(gameSurface)
    focusLayerSlider.update(gameSurface)
    onGridToOffGridSlider.update(gameSurface)
    blocksToEntitySlider.update(gameSurface)
    layerToTileSlider.update(gameSurface)
    gameSurface.blit(debugHeader, (20, 20))
    gameSurface.blit(layerHeader, (20, 80))
    gameSurface.blit(onGridToOffGridHeader, (20, 140))
    gameSurface.blit(layerBody, (gameWidth - 130, 80))
    gameSurface.blit(tileBody, (gameWidth - 150, 110))
    gameSurface.blit(blocksToEntityHeader, (20, 200))
    gameSurface.blit(layerToTileHeader, (20, 260))

# ----------------------------------------------------------------- holds all graphic functions -------
def render_graphics(mx, my):
    gameSurface.fill((30, 30, 30))

    if focusLayerSlider.state:
        handle_tile_graphics()
        
    elif not focusLayerSlider.state:
        speed = layer_speeds[layer]
        for tile in tiles[f'layer_{layer}']:
            if (tile.type == 8 and tile.typeIdentifier == 0) and (tile.damaged or tile.health <= 0): # - Breakable Door when Hit
                pygame.draw.rect( 
                    gameSurface,
                    (255,255,255),
                    (
                        tile.rect.x - camera[0] * speed,
                        tile.rect.y - camera[1] * speed,
                        tile.rect.w,
                        tile.rect.h
                    )
                )
                tile.damaged = False
            else:
                if tile.image_type:
                    draw_image_rect(tile, speed)
                    return
                draw_tile_rect(tile, speed)
        
        player.draw(gameSurface, camera)

    render_selections()
    
    if type[1] in utils.image_types[type[0]]:
        gameSurface.blit(types[type[0]][type[1]][0], (gameWidth - 128, 10, 64, 64))
    else:
        pygame.draw.rect(
            gameSurface,
            types[type[0]][type[1]],
            (gameWidth - 128, 10, 64, 64)
        )

    render_text()

    pygame.draw.circle(gameSurface, (255,255,255), (mx, my), 8, 1)
    if clicking:
        pygame.draw.circle(gameSurface, (255,255,255), (mx, my), 4)

# ------------------------------------------------------------------------------ selects a tile -------
def select_tile(current_tile):
    selected_tile = None
    if f"layer_{layer}" not in tiles:
        tiles[f"layer_{layer}"] = []
    for tile in tiles[f"layer_{layer}"]:
        speed = layer_speeds[layer]

        world_pos = (
            mx + camera[0] * speed,
            my + camera[1] * speed
        )

        if tile.rect.collidepoint(world_pos):
            selected_tile = (layer, tile)
            current_tile = []
            break
        
    return selected_tile, current_tile

# -------------------------------------------- checks to see if a tile already exists at a spot -------
def tile_exists(tiles, layer_key, x, y, typeIdentifier, type):
    if layer_key not in tiles:
        return False

    for t in tiles[layer_key]:
        if (
            t.rect.x == x and
            t.rect.y == y and
            t.type == type and
            t.typeIdentifier == typeIdentifier
        ):
            return True
    return False

# ------------------------------------------------------------------ creates a new on_grid tile -------
def new_tile(current_tile, tiles):
    posx = ((mx + camera[0] * layer_speeds[layer]) // 64) * 64
    posy = ((my + camera[1] * layer_speeds[layer]) // 64) * 64

    layer_key = f"layer_{layer}"
    if image_type and not tile_exists(tiles, layer_key, posx, posy, type[0], type[1]):
        if f'layer_{layer}' not in tiles:
            tiles[f'layer_{layer}'] = []
        if type[0] == 1 and type[1] == 1:
            tile = utils.ElderToad(posx, posy, 97, 92, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 1 and type[1] == 2:
            tile = utils.Pig(posx, posy, 67, 53, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 1 and type[1] == 3:
            tile = utils.SunflowerGaurd(posx, posy, 97, 92, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 0 and type[1] == 7:
            tile = utils.Lever(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), type[1], type[0], extraTypeInfo[0][7], 1)
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 0 and type[1] == 6:
            tile = utils.Door(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), type[1], type[0], extraTypeInfo[0][6], 1)
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 0 and type[1] == 73:
                tileKey = int(input("Enter a numerical key for the door: "))
                tileLevel = input("Enter the level for the door: ")
                tile = utils.SectioningDoor(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), type[1], type[0], extraTypeInfo[0][type[1]], 1, tileKey, tileLevel)
                tile.image_type = True
                tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 0 and (type[1] == 74 or type[1] == 75 or type[1] == 76 or type[1] == 77):
            windDelay = int(input("enter wind delay: "))
            tile = utils.Wind(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), type[1], type[0], extraTypeInfo[0][type[1]], 1, windDelay)
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 0 and (type[1] == 78 or type[1] == 79):
                tile = utils.FallThrough(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), type[1], type[0], extraTypeInfo[0][type[1]], 1)
                tile.image_type = True
                tiles[f'layer_{layer}'].append(tile)
        else:
            tile = utils.Tile(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), type[1], type[0])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
    else:
        if len(current_tile) == 0:
            current_tile.append([posx, posy])
        elif len(current_tile) == 1:
            current_tile.append([posx, posy])

            x1, y1 = current_tile[0]
            x2, y2 = current_tile[1]

            left = min(x1, x2)
            top = min(y1, y2)
            w = abs(x2 - x1) + 64
            h = abs(y2 - y1) + 64

            if f'layer_{layer}' not in tiles:
                tiles[f'layer_{layer}'] = []

            if type[0] == 0 and type[1] == 8: # added for the case where we have certain tyes of rects
                tiles[f'layer_{layer}'].append(
                    utils.BreakalbeDoor(left, top, w, h, type[1], type[0])
                )
            else:
                tiles[f'layer_{layer}'].append(
                    utils.Tile(left, top, w, h, type[1], type[0])
                )

            current_tile = []
        else:
            current_tile = [[posx, posy]]

    return current_tile

# ----------------------------------------------------------------- creates a new_off_grid_tile -------
def new_off_grid_tile(tiles):
    posx = mx + camera[0] * layer_speeds[layer]
    posy = my + camera[1] * layer_speeds[layer]

    w = extraTypeInfo[type[0]][type[1]]['idle'][0][0]
    h = extraTypeInfo[type[0]][type[1]]['idle'][0][1]

    if f'layer_{layer}' not in tiles:
        tiles[f'layer_{layer}'] = []
    # added for the case where there is an NPC tile

    layer_key = f"layer_{layer}"
    if not tile_exists(tiles, layer_key, posx, posy, type[0], type[1]):
        if type[0] == 1 and type[1] == 1:
            tile = utils.ElderToad(posx, posy, w, h, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 1 and type[1] == 2:
            tile = utils.Pig(posx, posy, w, h, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        elif type[0] == 1 and type[1] == 3:
            tile = utils.SunflowerGaurd(posx, posy, w, h, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        else: # if its not an NPC tile just move on with life
            tile = utils.Tile(posx, posy, w, h, type[1], type[0])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)

# -------------------------------------------------- deletes a tile weather off_grid or on_grid -------
def del_tile(current_tile, selected_tile, tiles):
    if selected_tile:
        layer_index, tile = selected_tile
        tiles[f'layer_{layer_index}'].remove(tile)
        selected_tile = None
    elif len(current_tile) == 1:
        current_tile = []
    
    return current_tile, selected_tile

# ----------------------------------------------------------------------- loads the current map -------
def load_current_map(current_map_index, camera, player, tiles):
    current_map_index = (current_map_index + 1) % len(map_files)
    map_name = map_files[current_map_index]
    tiles = utils.load_level(extraTypeInfo, types, os.path.join(mapFolder, map_name)) # , layer_cache, static_tiles
    for tile in tiles['layer_0']:
        if (tile.type == 0 and tile.typeIdentifier == 1):
            player.x, player.y = tile.rect.x, tile.rect.y

    camera = [0, 0]
    return tiles #, layer_cache, static_tiles

while running:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()
    mx, my = get_game_mouse_pos()

    if type[1] in utils.image_types[type[0]]:
        image_type = True
    else:
        image_type = False

    if selected_tile != None:
        if selected_tile[1].typeIdentifier == 1 or selected_tile[1].type == 73:
            selected_tile[1].facingRight = flip

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            
            if event.key == pygame.K_RETURN:
                map_name = input("enter map name: ")
                utils.save_map(f"maps/{map_name}.txt", tiles) #, static_tiles

            if event.key == pygame.K_RSHIFT and map_files:
                tiles = load_current_map(current_map_index, camera, player, tiles) #, layer_cache, static_tiles

            if event.key == pygame.K_BACKSPACE:
                current_tile, selected_tile = del_tile(current_tile, selected_tile, tiles)

            if event.key == pygame.K_LALT:
                layerToTile = not layerToTile

            if event.key == pygame.K_UP and type[1] < len(types[type[0]]) - 1:
                type[1] += 1

            if event.key == pygame.K_DOWN and type[1] > 0:
                type[1] -= 1
            
            if event.key == pygame.K_f:
                flip = not flip

        if event.type == pygame.MOUSEBUTTONDOWN:
            clicking = True
            mx, my = get_game_mouse_pos()

            slider_collision(mx, my)

            if layerToTileSlider.state:
                if event.button == 4:
                    layer += 1

                if event.button == 5:
                    layer -= 1

            elif not layerToTileSlider.state:
                if event.button == 4  and type[1] < len(types[type[0]]) - 1:
                    type[1] += 1

                if event.button == 5 and type[1] > 0:
                    type[1] -= 1

            if event.button == 1:
                selected_tile, current_tile = select_tile(current_tile)

            if event.button == 3:
                if onGridToOffGridSlider.state:
                    
                    current_tile = new_tile(current_tile, tiles)
                else:
                    new_off_grid_tile(tiles)

        if event.type == pygame.MOUSEBUTTONUP:
            clicking = False

    player.update(dt, keys, tiles, controller, (mx, my), camera)

    camera[0] += ((player.x - gameWidth  // 2) - camera[0]) * 0.1
    camera[1] += ((player.y - gameHeight // 2) - camera[1]) * 0.1

    
    player.debug = debugSlider.state

    render_graphics(mx, my)

    scaled = pygame.transform.scale(
        gameSurface,
        (screenWidth, screenHeight)
    )
    window.blit(scaled, (0, 0))
    pygame.display.flip()
