import pygame, sys, os
from player import Player
import level
import utils

pygame.init()

window = pygame.display.set_mode((1080, 640))
pygame.display.set_caption("Collision Test")
clock = pygame.time.Clock()

playerSpriteSheet = pygame.image.load('assets/Player.png').convert_alpha()
sliderSpriteSheet = pygame.image.load('assets/Slider.png').convert_alpha()
player = Player((200, 200), (64, 64), playerSpriteSheet)
debugSlider = utils.Slider(20,20,sliderSpriteSheet)
gridSlider = utils.Slider(20, 62, sliderSpriteSheet)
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
layer = 0
colors = {
    -1: (40,40,40),
    0: (120, 120, 120),
    1: (60,60,60)
}

layer_speeds = {
    -1: 0.75,
    0: 1,
    1: 1.15
}

running = True

current_tile = []

while running:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                level.save_map("maps/map.txt", tiles)
            if event.key == pygame.K_RSHIFT:
                if map_files:
                    current_map_index = (current_map_index + 1) % len(map_files)
                    map_name = map_files[current_map_index]

                    tiles = level.load_level(os.path.join(MAP_FOLDER, map_name))

                    camera = [0, 0]
                    player.x, player.y = 200, 200

                    print(f"Loaded map: {map_name}")

        if event.type == pygame.MOUSEBUTTONDOWN:
            if debugSlider.rect.collidepoint(event.pos):
                debugSlider.state = not debugSlider.state
            if gridSlider.rect.collidepoint(event.pos):
                gridSlider.state = not gridSlider.state
            if event.button == 4:
                if layer < 1:
                    layer += 1
            if event.button == 5:
                if layer > -1:
                    layer -= 1
            if event.button == 3:
                if len(current_tile) == 0:
                    current_tile.append([(((event.pos[0]+camera[0]*layer_speeds[layer]) // 64) * 64), (((event.pos[1]+camera[1]*layer_speeds[layer]) // 64) * 64)])
                elif len(current_tile) == 1:
                    current_tile.append([(((event.pos[0]+camera[0]*layer_speeds[layer]) // 64) * 64), (((event.pos[1]+camera[1]*layer_speeds[layer]) // 64) * 64)])

                    x1, y1 = current_tile[0]
                    x2, y2 = current_tile[1]

                    left   = min(x1, x2)
                    top    = min(y1, y2)
                    right  = max(x1, x2)
                    bottom = max(y1, y2)

                    w = (right - left) + 64
                    h = (bottom - top) + 64

                    tiles[f'layer_{layer}'].append(level.Tile(left, top, w, h, layer))
                else:
                    current_tile = []
                    current_tile.append([(((event.pos[0]+camera[0]*layer_speeds[layer]) // 64) * 64), (((event.pos[1]+camera[1]*layer_speeds[layer]) // 64) * 64)])

    player.update(dt, keys, tiles)

    camera[0] += ((player.x - 540) - camera[0]) * 0.1
    camera[1] += ((player.y - 320) - camera[1]) * 0.1

    window.fill((30, 30, 30))
    
    if debugSlider.state:
        player.debug = True
    else:
        player.debug = False
    
    for tile in tiles['layer_-1']:
        pygame.draw.rect(window,(40,40,40),(tile.rect.x - (camera[0] * 0.75), tile.rect.y - (camera[1] * 0.75), tile.rect.w, tile.rect.h))

    for tile in tiles['layer_0']:
        pygame.draw.rect(window,(120, 120, 120),(tile.rect.x - camera[0], tile.rect.y - camera[1], tile.rect.w, tile.rect.h))

    player.draw(window, camera)

    for tile in tiles['layer_1']:
        pygame.draw.rect(window,(60,60,60),(tile.rect.x - (camera[0] * 1.15), tile.rect.y - (camera[1] * 1.15), tile.rect.w, tile.rect.h))

    if gridSlider.state: utils.draw_grid(window, camera, layer_speeds[layer])

    if len(current_tile) == 1:
        x2 = (((pygame.mouse.get_pos()[0]+camera[0]*layer_speeds[layer]) // 64) * 64)
        y2 = (((pygame.mouse.get_pos()[1]+camera[1]*layer_speeds[layer]) // 64) * 64)

        x1, y1 = current_tile[0]

        left   = min(x1, x2)
        top    = min(y1, y2)
        right  = max(x1, x2)
        bottom = max(y1, y2)

        w = (right - left) + 64
        h = (bottom - top) + 64

        pygame.draw.rect(window, (255,255,255), (left - (camera[0] * layer_speeds[layer]), top - (camera[1] * layer_speeds[layer]), w, h), 2)

    pygame.draw.rect(window, colors[layer], (1080-128, 10, 64, 64))
    debugSlider.update(window)
    gridSlider.update(window)
    pygame.display.update()
