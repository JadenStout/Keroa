import pygame, sys, math
from player import *

pygame.init()

window = pygame.display.set_mode((1080,640))
pygame.display.set_caption("Yoki")

running = True
last_time = pygame.time.get_ticks()
clock = pygame.time.Clock()

player = Player((200,200),(64,64),(50,50,50))
camera = [0,0]

while running:
    now = pygame.time.get_ticks()
    dt = (now - last_time) / 1000.0
    last_time = now

    keys = pygame.key.get_pressed()

    camera[0] += ((player.x - (1080 // 2) + (player.width // 2)) - camera[0]) * 0.05
    camera[1] += ((player.y - (640 // 2) + (player.height // 2)) - camera[1]) * 0.05

    player.update(dt, keys)
    player.collision(640)
    window.fill((20,20,20))
    player.draw(window,camera)

    pygame.draw.rect(window,(50,50,50),(0-camera[0],640-camera[1],1000,20))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    clock.tick(60)
    pygame.display.update()