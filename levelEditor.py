import pygame, sys, math
pygame.init()

window = pygame.display.set_mode((1080, 640))
pygame.display.set_caption("Keroa Level Editor")
clock = pygame.time.Clock()

running = True
scroll = [0,0]
layer = 0

while running:
    dt = clock.tick(60) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()


    pygame.display.update()