import pygame
import utils

class Player:
    def __init__(self, pos, size, color, chunkSize, playerSpriteSheet):
        self.x, self.y = pos
        self.width, self.height = size
        self.color = color
        self.velocity = [0, 0]
        self.chunkSize = chunkSize
        self.chunk_pos = [int(self.x // self.chunkSize), int(self.y // self.chunkSize)]

        self.on_ground = False
        self.jump_power = 10
        self.gravity = 28
        self.ground_speed = 4
        self.air_speed = 3
        self.movement = 0

        self.animations_info = {
            'idle': [[64, 64], 5, 0.12],
            'running': [[64, 64], 10, 0.12],
            'jumping': [[64, 64], 3, 0.12]
        }
        self.animations = utils.get_sprites(playerSpriteSheet, self.animations_info)
        self.current_animation = 'running'
        self.frame = 0
        self.flipped = False
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self, dt, keys):
        self.chunk_pos = [int(self.x // self.chunkSize), int(self.y // self.chunkSize)]

        self.movement = 0
        if keys[pygame.K_d]: self.movement += 1
        if keys[pygame.K_a]: self.movement -= 1

        if keys[pygame.K_SPACE] and self.on_ground:
            self.on_ground = False
            self.velocity[1] = -self.jump_power * 100

        if self.on_ground:
            self.velocity[0] = self.movement * self.ground_speed * 100
        else:
            self.velocity[0] = self.movement * self.air_speed * 100

        self.velocity[1] += self.gravity * 100 * dt

        self.x += self.velocity[0] * dt
        self.y += self.velocity[1] * dt

        if self.velocity[0] < 0: self.flipped = False
        if self.velocity[0] > 0: self.flipped = True

        if not self.on_ground:
            self.current_animation = 'jumping'
        elif self.velocity[0] == 0:
            self.current_animation = 'idle'
        else:
            self.current_animation = 'running'

    def collision(self, chunkMap):
        chunk_key = f'{self.chunk_pos[0]} : {self.chunk_pos[1]}'
        if chunk_key not in chunkMap:
            return
        
        print(chunkMap[chunk_key])
        for tile in chunkMap[chunk_key]:
            if self.velocity[1] >= 0 and (self.y + self.height >= tile.y + tile.height):
                print('1')
                self.velocity[1] = 0
                self.y = tile.y - self.height
                self.on_ground = True
            
    def draw(self, surface, camera):
        self.frame += self.animations_info[self.current_animation][2]
        if self.frame >= self.animations_info[self.current_animation][1]:
            self.frame = 0
        current_frame = int(self.frame)
        sprite = self.animations[self.current_animation][current_frame]
        surface.blit(pygame.transform.flip(sprite, self.flipped, False),(self.x - camera[0], self.y - camera[1]))
