import pygame
import utils

class Player:
    def __init__(self,pos, size, color):
        self.x, self.y = pos
        self.width, self.height = size
        self.color = color
        self.velocity = [0,0]

        self.on_ground = False
        self.jump_power = 10
        self.gravity = 28

        self.ground_speed = 4
        self.air_speed = 3

        self.movement = 0

        self.animations_info = {
            'idle': [[64,64], 5, 0.12],
            'running': [[64,64], 10, 0.12],
            'jumping': [[64,64], 3, 0.12]
        }

        self.spritesheet = pygame.image.load('player.png').convert_alpha()
        self.animations = utils.get_sprites(self.spritesheet,self.animations_info)
        self.current_animation = 'running'
        self.frame = 0
        self.flipped = False

    def update(self, dt, keys):

        self.movement = 0
        if keys[pygame.K_d]: self.movement += 1
        if keys[pygame.K_a]: self.movement -= 1

        if keys[pygame.K_SPACE]:
            if self.on_ground:
                self.on_ground = False
                self.velocity[1] = -(self.jump_power * 100)

        if self.on_ground:
            self.velocity[0] = self.movement * (self.ground_speed * 100)
        else:
            self.velocity[0] = self.movement * (self.air_speed * 100)

        self.velocity[1] += (self.gravity * 100) * dt
        self.x += self.velocity[0] * dt
        self.y += self.velocity[1] * dt

        if self.velocity[0] < 0:
            self.flipped = False
        if self.velocity[0] > 0:
            self.flipped = True
        
        if not self.on_ground:
            self.current_animation = 'jumping'
        elif self.velocity[0] == 0:
            self.current_animation = 'idle'
        else:
            self.current_animation = 'running'
        

    def collision(self, ground):
        bottom = self.y + self.height
        
        if bottom >= ground:
            self.y = ground - self.height
            self.vy = 0
            self.on_ground = True
        else:
            self.on_ground = False

    def draw(self, surface, camera):
        self.frame += self.animations_info[self.current_animation][2]
        if self.frame >= int(self.animations_info[self.current_animation][1]):
            self.frame = 0
        
        surface.blit(pygame.transform.flip(self.animations[self.current_animation][int(self.frame)], self.flipped, False), (self.x - camera[0], self.y - camera[1]))