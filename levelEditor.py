import pygame, sys, os
from player import Player
import level
import utils

pygame.init()

GAME_WIDTH  = 1080
GAME_HEIGHT = 640

display_info = pygame.display.Info()
SCREEN_WIDTH  = display_info.current_w
SCREEN_HEIGHT = display_info.current_h

window = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT),
    pygame.NOFRAME
)
pygame.display.set_caption("Collision Test")

game_surface = pygame.Surface((GAME_WIDTH, GAME_HEIGHT))
clock = pygame.time.Clock()

SCALE_X = SCREEN_WIDTH  / GAME_WIDTH
SCALE_Y = SCREEN_HEIGHT / GAME_HEIGHT

playerSpriteSheet = pygame.image.load('assets/Player.png').convert_alpha()
sliderSpriteSheet = pygame.image.load('assets/Slider.png').convert_alpha()

player = Player((200, 200), (64, 64), playerSpriteSheet)
debugSlider = utils.Slider(20, 20, sliderSpriteSheet)

player.debug = True

MAP_FOLDER = "maps"
map_files = [f for f in os.listdir(MAP_FOLDER) if f.endswith(".txt")]
map_files.sort()
current_map_index = 0

tiles = {
    'layer_-1': [],
    'layer_0': [],
    'layer_1': []
}

camera = [0, 0]
running = True

layer = 0
layer_speeds = {
    -1: 0.75,
    0: 1.0,
    1: 1.15
}

types = {
    0: (40, 40, 40),
    1: (50, 50, 50),
    2: (60, 60, 60),
    3: (150, 20, 20),
    4: (20, 20, 150),
    5: (20, 150, 20)
}

type = 0
amountOfTypes = 5

current_tile = []
selected_tile = None

def get_game_mouse_pos():
    mx, my = pygame.mouse.get_pos()
    return mx / SCALE_X, my / SCALE_Y

while running:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

            if event.key == pygame.K_RETURN:
                level.save_map("maps/map.txt", tiles)

            if event.key == pygame.K_RSHIFT and map_files:
                current_map_index = (current_map_index + 1) % len(map_files)
                map_name = map_files[current_map_index]
                tiles = level.load_level(os.path.join(MAP_FOLDER, map_name))
                camera = [0, 0]
                player.x, player.y = 200, 200
                print(f"Loaded map: {map_name}")

            if event.key == pygame.K_BACKSPACE:
                if selected_tile:
                    layer_index, tile = selected_tile
                    tiles[f'layer_{layer_index}'].remove(tile)
                    selected_tile = None
                elif len(current_tile) == 1:
                    current_tile = []

            if event.key == pygame.K_UP and type < amountOfTypes:
                type += 1

            if event.key == pygame.K_DOWN and type > 0:
                type -= 1

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = get_game_mouse_pos()

            if debugSlider.rect.collidepoint((mx, my)):
                debugSlider.state = not debugSlider.state

            if event.button == 4 and layer < 1:
                layer += 1

            if event.button == 5 and layer > -1:
                layer -= 1

            if event.button == 1:
                selected_tile = None
                for layer_name, tiles_list in tiles.items():
                    layer_index = int(layer_name.split('_')[1])
                    speed = layer_speeds[layer_index]

                    world_pos = (
                        mx + camera[0] * speed,
                        my + camera[1] * speed
                    )

                    for tile in tiles_list:
                        if tile.rect.collidepoint(world_pos):
                            selected_tile = (layer_index, tile)
                            current_tile = []
                            break

            if event.button == 3:
                posx = ((mx + camera[0] * layer_speeds[layer]) // 64) * 64
                posy = ((my + camera[1] * layer_speeds[layer]) // 64) * 64

                if len(current_tile) == 0:
                    current_tile.append([posx, posy])
                elif len(current_tile) == 1:
                    current_tile.append([posx, posy])

                    x1, y1 = current_tile[0]
                    x2, y2 = current_tile[1]

                    left   = min(x1, x2)
                    top    = min(y1, y2)
                    w = abs(x2 - x1) + 64
                    h = abs(y2 - y1) + 64

                    tiles[f'layer_{layer}'].append(
                        level.Tile(left, top, w, h, layer, type)
                    )
                else:
                    current_tile = [[posx, posy]]

    player.update(dt, keys, tiles)

    camera[0] += ((player.x - GAME_WIDTH  // 2) - camera[0]) * 0.1
    camera[1] += ((player.y - GAME_HEIGHT // 2) - camera[1]) * 0.1

    game_surface.fill((30, 30, 30))
    player.debug = debugSlider.state

    for layer_name, tiles_list in tiles.items():
        if layer_name != 'layer_1':
            layer_index = int(layer_name.split('_')[1])
            speed = layer_speeds[layer_index]
            for tile in tiles_list:
                pygame.draw.rect(
                    game_surface,
                    types[tile.type],
                    (
                        tile.rect.x - camera[0] * speed,
                        tile.rect.y - camera[1] * speed,
                        tile.rect.w,
                        tile.rect.h
                    )
                )

    player.draw(game_surface, camera)

    if len(current_tile) == 1:
        mx, my = get_game_mouse_pos()
        x1, y1 = current_tile[0]
        x2 = ((mx + camera[0] * layer_speeds[layer]) // 64) * 64
        y2 = ((my + camera[1] * layer_speeds[layer]) // 64) * 64

        left, top = min(x1, x2), min(y1, y2)
        w = abs(x2 - x1) + 64
        h = abs(y2 - y1) + 64

        pygame.draw.rect(
            game_surface,
            (255, 255, 255),
            (left - camera[0] * layer_speeds[layer],
             top  - camera[1] * layer_speeds[layer],
             w, h),
            2
        )

    if selected_tile:
        layer_index, tile = selected_tile
        speed = layer_speeds[layer_index]
        pygame.draw.rect(
            game_surface,
            (0, 0, 0),
            (
                tile.rect.x - camera[0] * speed,
                tile.rect.y - camera[1] * speed,
                tile.rect.w,
                tile.rect.h
            ),
            5
        )

    pygame.draw.rect(
        game_surface,
        types[type],
        (GAME_WIDTH - 128, 10, 64, 64)
    )

    debugSlider.update(game_surface)

    scaled = pygame.transform.scale(
        game_surface,
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    window.blit(scaled, (0, 0))
    pygame.display.flip()
