import pygame
import sys
import random
import math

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

class Particle:
    def __init__(self, loc, velocity, timer):
        self.x = loc[0]
        self.y = loc[1]
        self.vel = velocity
        self.timer = timer

    def update(self, gravity):
        self.x += self.vel[0]
        self.y += self.vel[1]
        self.vel[1] += gravity

class Spark():
    def __init__(self, loc, angle, speed, color, scale=1):
        self.loc = loc
        self.angle = angle
        self.speed = speed
        self.scale = scale
        self.color = color
        self.alive = True
        self.speedRate = 0.3
        self.angleRate = 0.1
        self.soul = False

    def point_towards(self, angle, rate):
        rotate_direction = ((angle - self.angle + math.pi * 3) % (math.pi * 2)) - math.pi
        try:
            rotate_sign = abs(rotate_direction) / rotate_direction
        except ZeroDivisionError:
            rotate_sing = 1
        if abs(rotate_direction) < rate:
            self.angle = angle
        else:
            self.angle += rate * rotate_sign

    def calculate_movement(self, dt):
        return [math.cos(self.angle) * self.speed * dt, math.sin(self.angle) * self.speed * dt]


    # gravity and friction
    def velocity_adjust(self, friction, force, terminal_velocity, dt):
        movement = self.calculate_movement(dt)
        movement[1] = min(terminal_velocity, movement[1] + force * dt)
        movement[0] *= friction
        self.angle = math.atan2(movement[1], movement[0])
        # if you want to get more realistic, the speed should be adjusted here

    def move(self, dt):
        movement = self.calculate_movement(dt)
        self.loc[0] += movement[0]
        self.loc[1] += movement[1]

        self.speed -= self.speedRate

        if self.speed <= 0:
            self.alive = False

    def draw(self, surf, offset=[0, 0]):
        if self.alive:
            
            if self.soul:
                points = [
                    [self.loc[0] + math.cos(self.angle) * self.speed * self.scale, self.loc[1] + math.sin(self.angle) * self.speed * self.scale],
                    [self.loc[0] + math.cos(self.angle + math.pi / 2) * self.speed * self.scale * 0.2, self.loc[1] + math.sin(self.angle + math.pi / 2) * self.speed * self.scale * 0.2],
                    [self.loc[0] - math.cos(self.angle) * self.speed * self.scale * 1.5, self.loc[1] - math.sin(self.angle) * self.speed * self.scale * 1.5],
                    [self.loc[0] + math.cos(self.angle - math.pi / 2) * self.speed * self.scale * 0.2, self.loc[1] - math.sin(self.angle + math.pi / 2) * self.speed * self.scale * 0.2],
                ]
                pygame.draw.circle(surf, (255,255,255), [self.loc[0] + math.cos(self.angle) * self.speed * self.scale, self.loc[1] + math.sin(self.angle) * self.speed * self.scale], 0.8*self.speed)
            else:
                points = [
                    [self.loc[0] + math.cos(self.angle) * self.speed * self.scale, self.loc[1] + math.sin(self.angle) * self.speed * self.scale],
                    [self.loc[0] + math.cos(self.angle + math.pi / 2) * self.speed * self.scale * 0.3, self.loc[1] + math.sin(self.angle + math.pi / 2) * self.speed * self.scale * 0.3],
                    [self.loc[0] - math.cos(self.angle) * self.speed * self.scale * 3.5, self.loc[1] - math.sin(self.angle) * self.speed * self.scale * 3.5],
                    [self.loc[0] + math.cos(self.angle - math.pi / 2) * self.speed * self.scale * 0.3, self.loc[1] - math.sin(self.angle + math.pi / 2) * self.speed * self.scale * 0.3],
                ]
            pygame.draw.polygon(surf, self.color, points)

class Emitter:
    def __init__(self, gravity=0.1):
        self.particles = []
        self.state = "water"
        self.gravity = gravity

        self.rainStartPos = [[100, 0], [700, 0]]
        self.rainEndPos = 600

        self.windDirection = "down"
        self.windSpacing = 10

        self.windPositions = {
            "left": [[[-self.windSpacing, 100], [-self.windSpacing, 300]], 800, [8, 0]],
            "right": [[[800 + self.windSpacing, 100], [800 + self.windSpacing, 500]], 0, [-8, 0]],
            "up": [[[100, -self.windSpacing], [500, -self.windSpacing]], 600, [0, 8]],
            "down": [[[100, 600 + self.windSpacing], [500, 600 + self.windSpacing]], 0, [0, -8]]
        }

    def make_rain(self):
        size = 2
        if random.randint(-2, 0) == -1:
            particle = Particle(
                [random.randint(self.rainStartPos[0][0], self.rainStartPos[1][0]),
                random.randint(self.rainStartPos[0][1] - 50 - size, self.rainStartPos[0][1] - size)],
                [0, random.randint(-10, 0)],
                size
            )

            self.particles.append(particle)
    
    def make_wind(self):
        size = random.randint(10,30)
        pos = [
            random.randint(self.windPositions[self.windDirection][0][0][0], self.windPositions[self.windDirection][0][1][0]),
            random.randint(self.windPositions[self.windDirection][0][0][1], self.windPositions[self.windDirection][0][1][1])
        ]
        vel = [
            self.windPositions[self.windDirection][2][0] * random.choice([1, 1.2, 1.5, 1.7, 2]),
            self.windPositions[self.windDirection][2][1] * random.choice([1, 1.2, 1.5, 1.7, 2])
        ]

        if random.randint(-1, 0) == -1:
            self.particles.append(Particle(pos, vel, size))
    
    def make_splash(self):
        for num in range(0,10):
            self.particles.append(Particle([mpos[0], mpos[1]], [random.randint(-2,2), random.randint(-3, -1)], random.randint(4, 8)))

    def update(self, surf):
        for particle in self.particles:

            if self.state == "water":
                self.gravity = 0.1
                particle.update(self.gravity)
                particle.timer -= 0.1
                pygame.draw.circle(surf, (99, 155,255), (int(particle.x), int(particle.y)), int(particle.timer))

                if particle.timer <= 0:
                    self.particles.remove(particle)

            elif self.state == "rain":
                self.gravity = 0.1
                particle.update(self.gravity)
                pygame.draw.line(surf, (99, 155, 255), (particle.x, particle.y), (particle.x, particle.y + particle.timer), random.randint(1,3))
            
                if particle.x + particle.timer >= self.rainEndPos:
                    self.particles.remove(particle)

            elif self.state == "wind":
                self.gravity = 0
                particle.update(self.gravity)

                if particle.timer < 40:
                    particle.timer += 0.3

                if self.windDirection == "left":
                    pygame.draw.line(surf, (211, 211, 236), (particle.x, particle.y), (particle.x+particle.timer, particle.y), 1)
                elif self.windDirection == "right":
                    pygame.draw.line(surf, (211, 211, 236), (particle.x, particle.y), (particle.x-particle.timer, particle.y), 1)
                elif self.windDirection == "up":
                    pygame.draw.line(surf, (211, 211, 236), (particle.x, particle.y), (particle.x, particle.y + particle.timer), 1)
                elif self.windDirection == "down":
                    pygame.draw.line(surf, (211, 211, 236), (particle.x, particle.y), (particle.x, particle.y - particle.timer), 1)
                
                if particle.timer >= 41:
                    self.particles.remove(particle)

emitter = Emitter(0.1)
emitter.state = "soul"

sparks = []

while running:
    dt = clock.tick(60) / 1000.0
    screen.fill((0, 0, 0))
    mpos = pygame.mouse.get_pos()

    emitter.update(screen)

    if emitter.state == "rain":
        emitter.make_rain()

    if emitter.state == "wind":
        emitter.make_wind()

    if emitter.state == "soul" or emitter.state == "spark":
        for i, spark in sorted(enumerate(sparks), reverse=True):
            if emitter.state == "soul":
                spark.speedRate = 0.2
                spark.soul = True
                spark.velocity_adjust(1.2, 1, 7, 2) # soul setting
                spark.move(0.5)
            else:
               spark.move(1) 
            spark.draw(screen)
            if not spark.alive:
                sparks.pop(i)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # water
                if emitter.state == "water":
                    emitter.make_splash()
                elif emitter.state == "soul" or emitter.state == "spark":
                    for num in range(0, 10):
                        sparks.append(Spark([mpos[0], mpos[1]], math.radians(random.randint(0, 360)), random.randint(6, 10), (255,255,255), 2))

    pygame.display.flip()

pygame.quit()
sys.exit()