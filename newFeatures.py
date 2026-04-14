import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 800, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# ---------------- SQUARE ---------------- #
class Square:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.vel_y = 0
        self.gravity = 0.5

    def update(self, water):
        in_water = self.rect.bottom > water.y

        if not in_water:
            # normal falling
            self.vel_y += self.gravity
        else:
            # how deep in water
            depth = min(self.rect.bottom - water.y, 100)

            # reduced gravity (buoyancy feel)
            self.vel_y += self.gravity * 0.2

            # viscosity (drag)
            self.vel_y *= 0.85

            # slight upward force (helps slow sinking)
            self.vel_y -= depth * 0.002

            # disturb water continuously
            index = int((self.rect.centerx - water.x) / water.spacing)
            water.splash(index, self.vel_y * 0.3)

        self.rect.y += self.vel_y

    def draw(self, surf):
        # transparent square
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        s.fill((255, 100, 100, 160))  # RGBA (last = transparency)
        surf.blit(s, self.rect.topleft)


# ---------------- WATER ---------------- #
class Water:
    def __init__(self, x, y, w, h, points=80):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

        self.points = points
        self.spacing = w / points

        self.heights = [y for _ in range(points)]
        self.velocities = [0 for _ in range(points)]

        self.target_height = y

        # tuning
        self.tension = 0.001
        self.damping = 0.01
        self.spread = 0.2

    def splash(self, index, velocity):
        if 0 <= index < self.points:
            self.velocities[index] += velocity

    def update(self):
        # spring motion
        for i in range(self.points):
            dy = self.target_height - self.heights[i]
            self.velocities[i] += self.tension * dy
            self.velocities[i] *= (1 - self.damping)
            self.heights[i] += self.velocities[i]

        # wave spreading
        for _ in range(8):
            left_deltas = [0] * self.points
            right_deltas = [0] * self.points

            for i in range(self.points):
                if i > 0:
                    delta = self.spread * (self.heights[i] - self.heights[i - 1])
                    left_deltas[i] = delta
                    self.velocities[i - 1] += delta

                if i < self.points - 1:
                    delta = self.spread * (self.heights[i] - self.heights[i + 1])
                    right_deltas[i] = delta
                    self.velocities[i + 1] += delta

            for i in range(self.points):
                if i > 0:
                    self.heights[i - 1] += left_deltas[i]
                if i < self.points - 1:
                    self.heights[i + 1] += right_deltas[i]

    def draw(self, surf):
        points = []

        # surface points
        for i in range(self.points):
            x = self.x + i * self.spacing
            y = self.heights[i]
            points.append((x, y))

        # bottom corners
        points.append((self.x + self.w, self.y + self.h))
        points.append((self.x, self.y + self.h))

        # water body
        pygame.draw.polygon(surf, (30, 100, 200), points)

        # white surface line
        for i in range(self.points - 1):
            pygame.draw.line(
                surf,
                (255, 255, 255),
                (self.x + i * self.spacing, self.heights[i]),
                (self.x + (i + 1) * self.spacing, self.heights[i + 1]),
                2
            )


# ---------------- MAIN ---------------- #
square = Square(200, 50)
water = Water(100, 300, 64*3, 64)

while True:
    screen.fill((20, 20, 30))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # update
    square.update(water)
    water.update()

    # draw
    water.draw(screen)
    square.draw(screen)

    pygame.display.flip()
    clock.tick(60)