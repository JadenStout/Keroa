import pygame, sys, os
from player import Player
import level
import utils

pygame.init()
pygame.joystick.init()

controller = utils.test_for_controller()

resolutions = {
    "1080x640": (1080, 640),
    "1280x720": (1280, 720),
    "1600x900": (1600, 900),
    "1920x1080": (1920, 1080),
}

currentResolution = "1920x1080"

screenWidth, screenHeight = resolutions[currentResolution]

gameWidth  = resolutions[currentResolution][0]
gameHeight = resolutions[currentResolution][1]

window = pygame.display.set_mode((screenWidth, screenHeight))
pygame.display.set_caption("Collision Test")

gameSurface = pygame.Surface((gameWidth, gameHeight))
clock = pygame.time.Clock()
pygame.mouse.set_visible(False)
clicking = False

debugFont = pygame.font.Font(None, 32)
debugHeader = debugFont.render('-Debug-', False, (255,255,255))
layerHeader = debugFont.render('-FocusLayer-', False, (255,255,255))
onGridToOffGridHeader = debugFont.render('-OnGrid-', False, (255,255,255))
blocksToEntityHeader = debugFont.render('-Entities | Blocks-', False, (255,255,255))
layerToTileHeader = debugFont.render('-Tile | Layer-', False, (255,255,255))

scaleX = screenWidth  / gameWidth
scaleY = screenHeight / gameHeight

playerSpriteSheet = pygame.image.load('assets/Player.png').convert_alpha()
healthSheet = pygame.image.load(utils.resource_path('assets/Heart.png')).convert_alpha()
sliderSpriteSheet = pygame.image.load('assets/Slider.png').convert_alpha()

player = Player((200, 200), (64, 64), playerSpriteSheet, healthSheet)
debugSlider = utils.Slider(20, 50, sliderSpriteSheet)
focusLayerSlider = utils.Slider(20, 106, sliderSpriteSheet)
onGridToOffGridSlider = utils.Slider(20, 162, sliderSpriteSheet)
blocksToEntitySlider = utils.Slider(20, 220, sliderSpriteSheet)
layerToTileSlider = utils.Slider(20, 220+58, sliderSpriteSheet)

player.debug = True

mapFolder = "maps"
map_files = [f for f in os.listdir(mapFolder) if f.endswith(".txt")]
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
layerToTile = False
layer_speeds = {
    -2: 0.75,
    -1: 1.0,
    0: 1.0,
    1: 1.0,
    2: 1.15,
    3: 1.35,
}

image_type = False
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

# type[0] iden, type[1] actual tile
type = [0, 0]


current_tile = []
selected_tile = None

playerSpawnPoint = [0,0]

def get_game_mouse_pos():
    mx, my = pygame.mouse.get_pos()
    return mx / scaleX, my / scaleY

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

def draw_image_rect(tile, speed):
    if (tile.type == 1 and tile.typeIdentifier == 1):
        tile.update(gameSurface, camera)
        tile.display_text(gameSurface, screenWidth, screenHeight)
    else:
        gameSurface.blit(types[tile.typeIdentifier][tile.type][0],
            (tile.rect.x - camera[0] * speed,
            tile.rect.y - camera[1] * speed))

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
            if type[1] in image_types[type[0]]:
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

def handle_specific_tiles(layer_name, num, tile, speed):
    if layer_name == 'layer_0': # -- collision tiles --
        if (tile.type == 5 and tile.typeIdentifier == 0):
            tile.update()
        if (tile.type == 1 and tile.typeIdentifier == 1):
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.textCounter += 1
        if (tile.type == 7 and tile.typeIdentifier == 0) and player.on_ground:
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tiles['layer_0'][num-1].open()
        if (tile.type == 8 and tile.typeIdentifier == 0):
            if player.attackRect and player.attackRect.colliderect(tile.rect):
                tile.hit()

    if (tile.type == 8 and tile.typeIdentifier == 0) and (tile.damaged or tile.health <= 0):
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

def handle_tile_graphics():
    # --- sandwhich the player between the tiles --
    for layer_name, tiles_list in tiles.items():
        layer_num = int(layer_name.split('_')[1])
        if layer_num < 1:
            layer_index = int(layer_name.split('_')[1])
            speed = layer_speeds[layer_index]
            for num, tile in enumerate(tiles_list):
                handle_specific_tiles(layer_name, num, tile, speed)
    
    # -- draws the player
    player.draw(gameSurface, camera)

    # -- draw tiles > 1 --
    for layer_name, tiles_list in tiles.items():
        layer_num = int(layer_name.split('_')[1])
        if layer_num >= 1:
            layer_index = int(layer_name.split('_')[1])
            speed = layer_speeds[layer_index]
            for num, tile in enumerate(tiles_list):
                handle_specific_tiles(layer_name, num, tile, speed)
                    
# holds tile updates as well as their graphics
def render_graphics(mx, my):
    gameSurface.fill((30, 30, 30))

    if focusLayerSlider.state:
        handle_tile_graphics()
        
    elif not focusLayerSlider.state:
        speed = layer_speeds[layer]
        for tile in tiles[f'layer_{layer}']:
            draw_tile_rect(tile, speed)
        
        player.draw(gameSurface, camera)

    render_selections()
    
    if type[1] in image_types[type[0]]:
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

def select_tile(current_tile):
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
    return selected_tile, current_tile

def new_tile(current_tile, tiles):
    posx = ((mx + camera[0] * layer_speeds[layer]) // 64) * 64
    posy = ((my + camera[1] * layer_speeds[layer]) // 64) * 64

    if image_type:
        if type[0] == 1 and type[1] == 1:
            tile = level.ElderToad(posx, posy, 97, 92, layer, type[1], extraTypeInfo[type[0]][type[1]])
            tile.image_type = True
            tiles[f'layer_{layer}'].append(tile)
        else:
            tile = level.Tile(posx, posy, types[type[0]][type[1]][0].get_width(), types[type[0]][type[1]][0].get_height(), layer, type[1], type[0])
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

            # added for the case where there is an NPC tile
            if type[0] == 1:
                if f'layer_{layer}' not in tiles: # -------------------------------------------------------------- Changed this to account for layers
                    tiles[f'layer_{layer}'] = []
                if type[1] == 0:
                    tiles[f'layer_{layer}'].append(
                            level.Tile(left, top, w, h, layer, type[1], type[0])
                        )
            else: # if its not an NPC tile just move on with life
                if f'layer_{layer}' not in tiles: # -------------------------------------------------------------- Changed this to account for layers
                    tiles[f'layer_{layer}'] = []
                tiles[f'layer_{layer}'].append(
                    level.Tile(left, top, w, h, layer, type[1], type[0])
                )

            current_tile = []
        else:
            current_tile = [[posx, posy]]
    
    return current_tile

def new_offgrid_tile(tiles):
    posx = mx + camera[0] * layer_speeds[layer]
    posy = my + camera[1] * layer_speeds[layer]

    w = extraTypeInfo[type[0]][type[1]]['idle'][0][0]
    h = extraTypeInfo[type[0]][type[1]]['idle'][0][1]

    # added for the case where there is an NPC tile
    if type[0] == 1 and type[1] == 1:
        tile = level.ElderToad(posx, posy, w, h, layer, type[1], extraTypeInfo[type[0]][type[1]])
        tile.image_type = True
        tiles[f'layer_{layer}'].append(tile)
    else: # if its not an NPC tile just move on with life
        tile = level.Tile(posx, posy, w, h, layer, type[1], type[0])
        tile.image_type = True
        tiles[f'layer_{layer}'].append(tile)

def del_tile(current_tile, selected_tile, tiles):
    if selected_tile:
        layer_index, tile = selected_tile
        tiles[f'layer_{layer_index}'].remove(tile)
        selected_tile = None
    elif len(current_tile) == 1:
        current_tile = []
    
    return current_tile, selected_tile

def load_current_map(current_map_index, camera, player, tiles):
    current_map_index = (current_map_index + 1) % len(map_files)
    map_name = map_files[current_map_index]
    tiles = level.load_level(extraTypeInfo, os.path.join(mapFolder, map_name))
    for tile in tiles['layer_0']:
        if (tile.type == 0 and tile.typeIdentifier == 1):
            player.x, player.y = tile.rect.x, tile.rect.y

    camera = [0, 0]
    print(f"Loaded map: {map_name}")
    
    return tiles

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

while running:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()
    mx, my = get_game_mouse_pos()

    if type[1] in image_types[type[0]]:
        image_type = True
    else:
        image_type = False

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
                tiles = load_current_map(current_map_index, camera, player, tiles)

            if event.key == pygame.K_BACKSPACE:
                current_tile, selected_tile = del_tile(current_tile, selected_tile, tiles)

            if event.key == pygame.K_LALT:
                layerToTile = not layerToTile

            if event.key == pygame.K_UP and type[1] < len(types[type[0]]) - 1:
                type[1] += 1

            if event.key == pygame.K_DOWN and type[1] > 0:
                type[1] -= 1

        if event.type == pygame.MOUSEBUTTONDOWN:
            clicking = True
            mx, my = get_game_mouse_pos()

            slider_collision(mx, my)

            if layerToTileSlider.state:
                if event.button == 4: # ---------------------------------------------------------------------- Changed this to account for layers
                    layer += 1

                if event.button == 5: # ---------------------------------------------------------------------- Changed this to account for layers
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
                    new_offgrid_tile(tiles)

        if event.type == pygame.MOUSEBUTTONUP:
            clicking = False

    player.update(dt, keys, tiles, controller)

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
