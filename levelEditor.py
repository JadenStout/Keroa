import pygame, sys
from player import Player
import level

pygame.init()

window = pygame.display.set_mode((1080, 640))
pygame.display.set_caption("Collision Test")
clock = pygame.time.Clock()

playerSpriteSheet = pygame.image.load('player.png').convert_alpha()
player = Player((200, 200), (64, 64), playerSpriteSheet)
player.debug = True
tiles = {
    'layer_-1': [],
    'layer_0': [],
    'layer_1': []
}
camera = [0, 0]

running = True

while running:
    dt = clock.tick(60) / 1000
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    player.update(dt, keys, tiles)

    camera[0] += ((player.x - 540) - camera[0]) * 0.1
    camera[1] += ((player.y - 320) - camera[1]) * 0.1

    window.fill((30, 30, 30))

    for tile in tiles['layer_-1']:
        pygame.draw.rect(window,(40,40,40),(tile.rect.x - (camera[0] * 0.75), tile.rect.y - (camera[1] * 0.75), tile.rect.w, tile.rect.h))

    for tile in tiles['layer_0']:
        pygame.draw.rect(window,(120, 120, 120),(tile.rect.x - camera[0], tile.rect.y - camera[1], tile.rect.w, tile.rect.h))

    player.draw(window, camera)

    for tile in tiles['layer_1']:
        pygame.draw.rect(window,(60,60,60),(tile.rect.x - (camera[0] * 1.15), tile.rect.y - (camera[1] * 1.15), tile.rect.w, tile.rect.h))

    pygame.display.update()
