import pygame, sys, utils
from player import Player
import level

pygame.init()
pygame.joystick.init()

controller = utils.test_for_controller()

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

window = pygame.display.set_mode((screenWidth, screenHeight), pygame.NOFRAME)
pygame.display.set_caption("Keroa: Echoes of the Fen")

gameSurface = pygame.Surface((gameWidth, gameHeight))
clock = pygame.time.Clock()
pygame.mouse.set_visible(False)
clicking = False

scaleX = screenWidth  / gameWidth
scaleY = screenHeight / gameHeight

playerSpriteSheet = pygame.image.load(utils.resource_path('assets/Player.png')).convert_alpha()
healthSheet = pygame.image.load(utils.resource_path('assets/Heart.png')).convert_alpha()
player = Player((200, 200), (64, 64), playerSpriteSheet, healthSheet)

camera = [0, 0]
running = True

image_types = {
    0: [6],
    1: [0, 1]
}

for num in range(9, 31):
    image_types[0].append(num)

extraTypeInfo = {
    0: {
        6: {
            "idle": [[64, 128], 1, 0.12]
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

for num in range(9, 31):
    extraTypeInfo[0][num] = {"idle": [[64, 64], 1, 0.12]}

types = {
    0: { # - Blocks -
        0: (15, 19, 19),
        1: (50, 50, 50),
        2: (60, 60, 60),
        3: (150, 20, 20),
        4: (20, 20, 150),
        5: (78, 185, 101), 
        6: [pygame.image.load(utils.resource_path('assets/0/6.png')).convert_alpha()],
        7: (193, 105, 64),
        8: (34, 32, 52),
        9: [pygame.image.load(utils.resource_path('assets/0/9.png')).convert_alpha()],
        10: [pygame.image.load(utils.resource_path('assets/0/10.png')).convert_alpha()],
        11: [pygame.image.load(utils.resource_path('assets/0/11.png')).convert_alpha()],
        12: [pygame.image.load(utils.resource_path('assets/0/12.png')).convert_alpha()],
        13: [pygame.image.load(utils.resource_path('assets/0/13.png')).convert_alpha()],
        14: [pygame.image.load(utils.resource_path('assets/0/14.png')).convert_alpha()],
        15: [pygame.image.load(utils.resource_path('assets/0/15.png')).convert_alpha()],
        16: [pygame.image.load(utils.resource_path('assets/0/16.png')).convert_alpha()],
        17: [pygame.image.load(utils.resource_path('assets/0/17.png')).convert_alpha()],
        18: [pygame.image.load(utils.resource_path('assets/0/18.png')).convert_alpha()],
        19: [pygame.image.load(utils.resource_path('assets/0/19.png')).convert_alpha()],
        20: [pygame.image.load(utils.resource_path('assets/0/20.png')).convert_alpha()],
        21: [pygame.image.load(utils.resource_path('assets/0/21.png')).convert_alpha()],
        22: [pygame.image.load(utils.resource_path('assets/0/22.png')).convert_alpha()],
        23: [pygame.image.load(utils.resource_path('assets/0/23.png')).convert_alpha()],
        24: [pygame.image.load(utils.resource_path('assets/0/24.png')).convert_alpha()],
        25: [pygame.image.load(utils.resource_path('assets/0/25.png')).convert_alpha()],
        26: [pygame.image.load(utils.resource_path('assets/0/26.png')).convert_alpha()],
        27: [pygame.image.load(utils.resource_path('assets/0/27.png')).convert_alpha()],
        28: [pygame.image.load(utils.resource_path('assets/0/28.png')).convert_alpha()],
        29: [pygame.image.load(utils.resource_path('assets/0/29.png')).convert_alpha()],
        30: [pygame.image.load(utils.resource_path('assets/0/30.png')).convert_alpha()],
    },
    1: { # - Entities -
        0: [pygame.image.load(utils.resource_path('assets/1/0.png')).convert_alpha()],
        # gets the first image from the entities animation
        1: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/1.png')).convert_alpha(), extraTypeInfo[1][1])["idle"][0]]
    }
}

layer_speeds = {
    -2: 0.75,
    -1: 1.0,
    0: 1.0,
    1: 1.0,
    2: 1.15,
    3: 1.35,
}

ui_stack = {}

tiles = level.load_level(extraTypeInfo)
for tile in tiles['layer_0']:
    if tile.type == 0 and tile.typeIdentifier == 1:
        player.x, player.y = tile.rect.x, tile.rect.y

darkness = utils.darkness((gameSurface.width, gameSurface.height), alpha=120)
player_light = utils.light(pos=(0, 0), radius=700, partitions=30)

def get_game_mouse_pos():
    mx, my = pygame.mouse.get_pos()
    return mx / scaleX, my / scaleY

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

def draw_image_rect(tile, speed):
    if (tile.type == 1 and tile.typeIdentifier == 1):
        tile.update(gameSurface, camera)
        tile.display_text(gameSurface, screenWidth, screenHeight)
    else:
        gameSurface.blit(types[tile.typeIdentifier][tile.type][0],
            (tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed))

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

def handle_specific_tiles(layer_name, num, tile, speed, ui_stack):
    if layer_name == 'layer_0':
        if tile.type == 5 and tile.typeIdentifier == 0:
            tile.update()
        if tile.type == 1 and tile.typeIdentifier == 1:
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.textCounter += 1
            ui_stack[0] = tile.display_text(gameSurface, screenWidth, screenHeight)
        if tile.type == 7 and tile.typeIdentifier == 0 and player.on_ground:
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tiles['layer_0'][num-1].open()
        if tile.type == 8 and tile.typeIdentifier == 0:
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.hit()

    if tile.type == 8 and tile.typeIdentifier == 0 and (tile.damaged or tile.health <= 0):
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

def render_tiles():
    # --- sandwhich the player between the tiles --
    for layer_name, tiles_list in tiles.items():
        layer_num = int(layer_name.split('_')[1])
        if layer_num < 1:
            layer_index = int(layer_name.split('_')[1])
            speed = layer_speeds[layer_index]
            for num, tile in enumerate(tiles_list):
                handle_specific_tiles(layer_name, num, tile, speed, ui_stack)
    
    # -- draws the player
    ui_stack[1] = player.draw(gameSurface, camera)

    # -- draw tiles > 1 --
    for layer_name, tiles_list in tiles.items():
        layer_num = int(layer_name.split('_')[1])
        if layer_num >= 1:
            layer_index = int(layer_name.split('_')[1])
            speed = layer_speeds[layer_index]
            for num, tile in enumerate(tiles_list):
                handle_specific_tiles(layer_name, num, tile, speed, ui_stack)

def draw_ui():
    for sprite_item, sprites in ui_stack.items():
        for index, spriteImage in sprites.items():
            gameSurface.blit(spriteImage[0], spriteImage[1])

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
