import pygame, sys, utils
from player import Player
import level

pygame.init()
pygame.joystick.init()

controller = utils.test_for_controller()

currentResolution = "1920x1080"
resolutions = {
    "1080x640": (1080, 640),
    "1280x720": (1280, 720),
    "1600x900": (1600, 900),
    "960x540" : (960, 540),
    "1920x1080": (1920, 1080),
}


screenWidth, screenHeight = (1920, 1080)
gameWidth  = resolutions[currentResolution][0]
gameHeight = resolutions[currentResolution][1]
scaleX = screenWidth  / gameWidth
scaleY = screenHeight / gameHeight

window = pygame.display.set_mode((screenWidth, screenHeight), pygame.NOFRAME)
pygame.display.set_caption("Keroa: Echoes of the Fen")
gameSurface = pygame.Surface((gameWidth, gameHeight))
pygame.mouse.set_visible(False)
clock = pygame.time.Clock()
clicking = False

playerSpriteSheet = pygame.image.load(utils.resource_path('assets/Player.png')).convert_alpha()
healthSheet = pygame.image.load(utils.resource_path('assets/Heart.png')).convert_alpha()
player = Player((200, 200), (64, 64), playerSpriteSheet, healthSheet)

camera = [0, 0]
running = True

image_types = {
    0: [6, 7],
    1: [0, 1]
}

layer_speeds = {
    -2: 1.0,
    -1: 1.0,
    0: 1.0,
    1: 1.0,
    2: 1.05,
    3: 1.35,
}

extraTypeInfo = {
    0: {
        6: {
            "idle": [[64, 128], 1, 0.12]
        },
        7: {
            "idle": [[64, 64], 1, 0.12],
            "closing": [[64, 64], 10, 0.2],
            "closed": [[64, 64], 1, 0.12]
        }
        
    },
    1: {
        0: {
            "idle": [[128, 128], 1, 0.12],
        },
        1: {
            "idle": [[97, 92], 1, 0.12],
            "blink": [[97, 92], 4, 0.12]
        }
    }
}

types = {
    0: { # - Blocks -
        0: (0,0,0), # old - 15, 19, 19
        1: (50, 50, 50),
        2: (60, 60, 60),
        3: (150, 20, 20),
        4: (20, 20, 150),
        5: (78, 185, 101),
        6: [pygame.image.load(utils.resource_path('assets/0/6.png')).convert_alpha()],
        7: [pygame.image.load(utils.resource_path('assets/0/7.png')).convert_alpha().subsurface((0, 0, 64, 64))],
        8: (34, 32, 52),
    },
    1: { # - Entities -
        0: [pygame.image.load(utils.resource_path('assets/1/0.png')).convert_alpha()],
        # gets the first image from the entities animation
        1: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/1.png')).convert_alpha(), extraTypeInfo[1][1])["idle"][0]]
    }
}

for num in range(9, 48):
    types[0][num] = [pygame.image.load(utils.resource_path('assets/0/'+ str(num) + '.png')).convert_alpha()]
    extraTypeInfo[0][num] = {"idle": [[64, 64], 1, 0.12]}
    image_types[0].append(num)

ui_stack = {}
static_tiles = {}
layer_cache = {}

blur_rect = pygame.Rect(0,0,gameWidth,gameHeight)
darkness = utils.darkness((gameSurface.width, gameSurface.height), alpha=120)
player_light = utils.light(pos=(0, 0), radius=700, partitions=30)

tiles, layer_cache, static_tiles = level.load_level(extraTypeInfo, types)

for tile in tiles['layer_0']:
    if tile.type == 0 and tile.typeIdentifier == 1:
        player.x, player.y = tile.rect.x, tile.rect.y

# ---------------------------------------------------------- Returns the correct mouse position -------
def get_game_mouse_pos():
    mx, my = pygame.mouse.get_pos()
    return mx / scaleX, my / scaleY

# --------------------------------------------------------------------------- Draws image tiles -------
def draw_image_rect(tile, speed):
    if (tile.type == 1 and tile.typeIdentifier == 1):
        tile.update(gameSurface, camera)
        ui_stack[0] = tile.display_text(gameWidth, gameHeight)
    elif (tile.type == 7 and tile.typeIdentifier == 0):
        tile.update()
        gameSurface.blit(tile.frame,
            (tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed))
    else:
        gameSurface.blit(types[tile.typeIdentifier][tile.type][0],
            (tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed))

# ---------------------------------------------------------------------- Draws basic fill tiles -------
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

# ------------------------------------------------------------------------- Handles tile events -------
def handle_specific_tiles(layer_name, num, tile, ui_stack):
    if layer_name == 'layer_0':
        if tile.type == 5 and tile.typeIdentifier == 0: # ------------------------------------------------- Timed Tile ----
            tile.update()
        if tile.type == 1 and tile.typeIdentifier == 1: # ------------------------------------------------- Elder Toad ----
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.textCounter += 1
            ui_stack[0] = tile.display_text(screenWidth, screenHeight)
        if tile.type == 7 and tile.typeIdentifier == 0 and player.on_ground: # --------------------------------- Lever ----
            if player.attackRect and player.attackRect.colliderect(tile.rect) and tile.currentAnimation != "closed":
                tile.hit()
                tiles['layer_0'][num-1].open()
        if tile.type == 8 and tile.typeIdentifier == 0: # --------------------------------------------- Breakable Door ----
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.hit()

# ----------------------------------------------------------------------- Handles tile graphics -------
def handle_specific_tile_grahics(tile, speed):
    if tile.type == 8 and tile.typeIdentifier == 0 and (tile.damaged or tile.health <= 0): # - Breakable Door when Hit ----
        pygame.draw.rect(
            gameSurface,
            (255, 255, 255),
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

# ----------------------------------------------------------------------- Renders static layers -------
def render_static_layer(layer_name, speed):
    if layer_name in layer_cache:
        surf = layer_cache[layer_name]["surface"]
        offset = layer_cache[layer_name]["offset"]

        gameSurface.blit(surf,
            (offset[0] -camera[0] * speed,
            offset[1] -camera[1] * speed))

# --------------------------------------------------------------------------- Renders all tiles -------
def render_tiles():
    # sort layers numerically so draw order is correct
    sorted_layers = sorted(
        tiles.keys(),
        key=lambda l: int(l.split("_")[1])
    )

    for layer_name in sorted_layers:
        layer_index = int(layer_name.split("_")[1])
        speed = layer_speeds[layer_index]
        tiles_list = tiles[layer_name]

        # --- draw static cached layer ---
        render_static_layer(layer_name, speed)

        # --- draw dynamic tiles ---
        for num, tile in enumerate(tiles_list):
            if not utils.tile_visible(tile, camera, speed, gameWidth, gameHeight):
                continue

            handle_specific_tiles(layer_name, num, tile, ui_stack)
            handle_specific_tile_grahics(tile, speed)

        # --- draw player exactly at layer 0 ---
        if layer_index == 0:
            ui_stack[1] = player.draw(gameSurface, camera)

# ------------------------------------------------------------------------------ Renders all ui -------
def draw_ui():
    for sprite_item, sprites in ui_stack.items():
        for index, spriteImage in sprites.items():
            gameSurface.blit(pygame.transform.scale(spriteImage[0], (spriteImage[0].get_width() // scaleX, spriteImage[0].get_height() // scaleY )), spriteImage[1])

# ------------------------------------------------------------------------ Renders all graphics -------
def render_graphics(mx, my):
    gameSurface.fill((30, 30, 30))
    last_stack = ui_stack.copy()

    render_tiles()

    darkness.begin()
    darkness.apply(player_light)
    darkness.end(gameSurface)

    if last_stack != ui_stack:
        draw_ui()

    if controller is None:
        pygame.draw.circle(gameSurface, (255, 255, 255), (mx, my), 8, 1)
        if clicking:
            pygame.draw.circle(gameSurface, (255, 255, 255), (mx, my), 4)

# ------------------------------------------------------------------------------ Main game loop -------
while running:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()
    mx, my = get_game_mouse_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

        if controller is None:
            if event.type == pygame.MOUSEBUTTONDOWN:
                clicking = True
            if event.type == pygame.MOUSEBUTTONUP:
                clicking = False

    player.update(dt, keys, tiles, controller)

    camera[0] += ((player.x - gameWidth // 2) - camera[0]) * 0.1
    camera[1] += ((player.y - gameHeight // 2) - camera[1]) * 0.1

    render_graphics(mx, my)

    player_light.pos[0] = player.x + (player.width/2) - camera[0]
    player_light.pos[1] = player.y + (player.height/2) - camera[1]

    scaled = pygame.transform.scale(
        gameSurface,
        (screenWidth, screenHeight)
    )
    window.blit(scaled, (0, 0))
    pygame.display.flip()
