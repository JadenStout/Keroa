import pygame, sys
from player import Player
import level

pygame.init()

# ==============================
# RESOLUTION SETUP
# ==============================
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

# ==============================
# LOAD ASSETS
# ==============================
playerSpriteSheet = pygame.image.load('assets/Player.png').convert_alpha()
player = Player((200, 200), (64, 64), playerSpriteSheet)

tiles = level.load_level()
camera = [0, 0]

running = True

# ==============================
# MAIN LOOP
# ==============================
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

    # ==============================
    # UPDATE
    # ==============================
    player.update(dt, keys, tiles)

    camera[0] += ((player.x - GAME_WIDTH  // 2) - camera[0]) * 0.1
    camera[1] += ((player.y - GAME_HEIGHT // 2) - camera[1]) * 0.1

    # ==============================
    # DRAW
    # ==============================
    game_surface.fill((30, 30, 30))

    for tile in tiles['layer_-1']:
        pygame.draw.rect(
            game_surface,
            (40, 40, 40),
            (
                tile.rect.x - camera[0] * 0.75,
                tile.rect.y - camera[1] * 0.75,
                tile.rect.w,
                tile.rect.h
            )
        )

    for tile in tiles['layer_0']:
        pygame.draw.rect(
            game_surface,
            (120, 120, 120),
            (
                tile.rect.x - camera[0],
                tile.rect.y - camera[1],
                tile.rect.w,
                tile.rect.h
            )
        )

    player.draw(game_surface, camera)

    for tile in tiles['layer_1']:
        pygame.draw.rect(
            game_surface,
            (60, 60, 60),
            (
                tile.rect.x - camera[0] * 1.15,
                tile.rect.y - camera[1] * 1.15,
                tile.rect.w,
                tile.rect.h
            )
        )

    # ==============================
    # SCALE TO SCREEN
    # ==============================
    scaled = pygame.transform.scale(
        game_surface,
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    window.blit(scaled, (0, 0))
    pygame.display.flip()

