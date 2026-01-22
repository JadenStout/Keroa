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
pygame.display.set_caption("Collision Test")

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

types = {
    0: { # - Blocks -
        0: (40, 40, 40),
        1: (50, 50, 50),
        2: (60, 60, 60),
        3: (150, 20, 20),
        4: (20, 20, 150),
        5: (78, 185, 101), 
        6: (255, 250, 143),
        7: (193, 105, 64),
        8: (34, 32, 52) 
    },
    1: { # - Entities -
        0: (20, 20, 150),
        1: (106, 190, 48)
    }
}

extraTypeInfo = {
    1: {
        1: {
            "idle": [[97, 92], 1, 0.12],
            "blink": [[97, 92], 4, 0.12]
        }
    }
}

layer_speeds = {
    -1: 0.75,
    0: 1.0,
    1: 1.15
}

tiles = level.load_level(extraTypeInfo)
for tile in tiles['layer_0']:
    if tile.type == 0 and tile.typeIdentifier == 1:
        player.x, player.y = tile.rect.x, tile.rect.y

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

def draw_tile_rect(tile, speed):
    if tile.type == 1 and tile.typeIdentifier == 1:
        tile.update(gameSurface, camera)
        tile.display_text(gameSurface, screenWidth, screenHeight)
    else:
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

def render_graphics(mx, my):
    gameSurface.fill((30, 30, 30))
    for layer_name, tiles_list in tiles.items():
        layer_index = int(layer_name.split('_')[1])
        speed = layer_speeds.get(layer_index, 1.0)

        for num, tile in enumerate(tiles_list):
            if not tile_visible(tile, camera, speed, gameWidth, gameHeight):
                continue

            if layer_name == 'layer_0':
                if tile.type == 5 and tile.typeIdentifier == 0:
                    tile.update()
                if tile.type == 1 and tile.typeIdentifier == 1:
                    if player.attackRect and player.attackRect.colliderect(tile.rect):
                        tile.textCounter += 1
                    tile.display_text(gameSurface, screenWidth, screenHeight)
                if tile.type == 7 and tile.typeIdentifier == 0 and player.on_ground:
                    if player.attackRect and player.attackRect.colliderect(tile.rect):
                        tiles['layer_0'][num-1].open()
                if tile.type == 8 and tile.typeIdentifier == 0:
                    if player.attackRect and player.attackRect.colliderect(tile.rect):
                        tile.hit()

            if not (tile.typeIdentifier == 1 and tile.type == 0):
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
                    draw_tile_rect(tile, speed)

    player.draw(gameSurface, camera)

    for tile in tiles['layer_1']:
        speed = 1.15
        if not tile_visible(tile, camera, speed, gameWidth, gameHeight):
            continue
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

    scaled = pygame.transform.scale(
        gameSurface,
        (screenWidth, screenHeight)
    )
    window.blit(scaled, (0, 0))
    pygame.display.flip()
