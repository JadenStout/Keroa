import pygame
import sys
import random

pygame.init()

screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()

running = True

# a particle is...
# a thing that exists at a location
# it will move around
# it will change over time
# typically dissappears over time

# [loc, velocity, timer]
particles = []

mode = "wind"
gravity = 0.1

rainStartPos = [[100, 0], [700, 0]]
rainEndPos = 600

windDirection = "right"
windSpacing = 10

windPositions = {
    "left": [[[-windSpacing, 100], [-windSpacing, 300]], 800, [8, 0]],
    "right": [[[800 + windSpacing, 100], [800 + windSpacing, 500]], 0, [-10, 0]],
    "up": [[[100, -windSpacing], [500, -windSpacing]], 600, [0, 10]],
    "down": [[[100, 600 + windSpacing], [500, 600 + windSpacing]], 0, [0, -10]]
}

while running:
    dt = clock.tick(60) / 1000.0
    screen.fill((0, 0, 0))
    mpos = pygame.mouse.get_pos()

    for particle in particles:
        if mode == "water":
            particle[0][0] += particle[1][0]
            particle[0][1] += particle[1][1]
            particle[1][1] += gravity
            particle[2] -= 0.1

            pygame.draw.circle(screen, (99, 155,255), (int(particle[0][0]), int(particle[0][1])), int(particle[2]))

            # dont remove stuff during iteration
            if particle[2] <= 0:
                particles.remove(particle)

        elif mode == "rain":
            particle[0][1] += particle[1][1]
            particle[1][1] += gravity

            pygame.draw.line(screen, (99, 155, 255), particle[0], (particle[0][0], particle[0][1] + particle[2]), random.randint(1,3))
            
            if particle[0][1] + particle[2] >= rainEndPos:
                particles.remove(particle)

        elif mode == "wind":
            particle[0][0] += particle[1][0]
            particle[0][1] += particle[1][1]
            if particle[2] < 40:
                particle[2] += 0.3

            if windDirection == "left":
                pygame.draw.line(screen, (211, 211, 236), particle[0], (particle[0][0]+particle[2], particle[0][1]), 1)
            elif windDirection == "right":
                pygame.draw.line(screen, (211, 211, 236), particle[0], (particle[0][0]-particle[2], particle[0][1]), 1)
            elif windDirection == "up":
                pygame.draw.line(screen, (211, 211, 236), particle[0], (particle[0][0], particle[0][1] + particle[2]), 1)
            elif windDirection == "down":
                pygame.draw.line(screen, (211, 211, 236), particle[0], (particle[0][0], particle[0][1] - particle[2]), 1)
            
            if particle[2] >= 41:
                particles.remove(particle)

    if mode == "rain":
        size = 2
        if random.randint(-2, 0) == -1:
            particles.append([

                [random.randint(rainStartPos[0][0], rainStartPos[1][0]),
                random.randint(rainStartPos[0][1] - 50 - size, rainStartPos[0][1] - size)],
                [0, random.randint(-10, 0)],
                size
            
            ])

    if mode == "wind":
        size = random.randint(10,30)
        pos = [
            random.randint(windPositions[windDirection][0][0][0], windPositions[windDirection][0][1][0]),
            random.randint(windPositions[windDirection][0][0][1], windPositions[windDirection][0][1][1])
        ]
        vel = [
            windPositions[windDirection][2][0] * random.choice([1, 1.2, 1.5, 1.7, 2]),
            windPositions[windDirection][2][1] * random.choice([1, 1.2, 1.5, 1.7, 2])
        ]

        if random.randint(-1, 0) == -1:
            particles.append([pos, vel, size])

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # water
                if mode == "water":
                    for num in range(0,10):
                        particles.append([[mpos[0], mpos[1]], [random.randint(-2,2), random.randint(-3, -1)], random.randint(4, 8)])

    pygame.display.flip()

pygame.quit()
sys.exit()