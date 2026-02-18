import pygame
import utils
import math

class Player:
    def __init__(self, pos, size, sprite_sheet, health_sheet):
        self.x, self.y = pos
        self.width, self.height = size

        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.velocity = pygame.Vector2(0, 0)

        self.speed = 300
        self.gravity = 2000
        self.jump_power = 800

        self.on_ground = False
        self.facing_right = True
        self.layer = 0

        self.health = 3

        # -------- WALL BOOST SYSTEM --------
        self.on_wall = False
        self.wall_dir = 0
        self.wall_stick_pos = pygame.Vector2(self.x, self.y)
        self.wall_boost_radius = 120
        self.wall_boost_power = 900
        self.wall_aim_vec = pygame.Vector2(0, 0)
        self.skip_gravity_frames = 0
        # ----------------------------------

        # frame size, length, speed
        self.animations_info = {
            "idle":     [[64, 64], 5, 0.12],
            "running":  [[64, 64], 10, 0.12],
            "jumping":  [[64, 64], 4, 0.17],
            "onWall":   [[64, 64], 1, 0.12],
        }

        self.health_info = {
            "alive": [[32,39], 1, 0.12],
            "dead": [[32,39], 1, 0.12],
        }

        self.animations = utils.get_sprites(sprite_sheet, self.animations_info)
        self.hearts = utils.get_sprites(health_sheet, self.health_info)

        self.current_animation = "idle"
        self.frame_index = 0

        self.debug = False
        self.ground_tile = None
        self.jumpWasDown = False
        self.mouseWasPressed = False

        # -------- Combat --------
        self.attackRect = None
        self.attackCooldown = 30
        self.attackCooldownMax = 30
        self.upAttack = None
        self.attackSize = 128

        self.weapon = "BigSword"
        self.weapon_image = None
        self.weapon_frame_index = None
        self.equip_weapon(self.weapon)

        self.attackAnimations = utils.get_sprites(
            pygame.image.load(utils.resource_path(f"assets\\weaponSlash.png")).convert_alpha(),
            {"SlashBasic": [[110, 30], 6, 0.12]}
        )

    # -----------------------------------------------------

    def equip_weapon(self, name):
        self.weapon = name
        self.weapon_image = pygame.image.load(
            utils.resource_path(f"assets\\weapons\\{self.weapon}.png")
        ).convert_alpha()

    # -----------------------------------------------------

    def update_animation(self):
        info = self.animations_info[self.current_animation]
        frame_speed = info[2]
        frame_count = info[1]

        self.frame_index += frame_speed
        if self.frame_index >= frame_count:
            self.frame_index = 0

    # ✅ YOUR ORIGINAL LOGIC RESTORED
    def set_animation(self):
        if self.on_wall:
            self.current_animation = "onWall"
        elif not self.on_ground:
            self.current_animation = "jumping"
        elif self.velocity.x == 0:
            self.current_animation = "idle"
        else:
            self.current_animation = "running"

    # -----------------------------------------------------

    def left_clicked(self):
        pressed = pygame.mouse.get_pressed()[0]
        if pressed and not self.mouseWasPressed:
            self.mouseWasPressed = True
            return True

        if not pressed:
            if self.attackCooldown < self.attackCooldownMax:
                self.attackCooldown += 1
            self.mouseWasPressed = False

        return False

    # -----------------------------------------------------

    def update_wall_aim(self, camera):
        center = pygame.Vector2(self.rect.center)
        mouse = pygame.Vector2(pygame.mouse.get_pos()) + camera

        vec = mouse - center
        if vec.length() > self.wall_boost_radius:
            vec.scale_to_length(self.wall_boost_radius)

        self.wall_aim_vec = vec

        if vec.length() > 0:
            self.facing_right = vec.x > 0

    # -----------------------------------------------------

    def update(self, dt, keys, tiles, controller, camera=(0,0)):

        # ===== WALL STICK MODE =====
        if self.on_wall:
            self.velocity.xy = (0, 0)
            self.rect.topleft = self.wall_stick_pos
            self.x, self.y = self.wall_stick_pos

            self.update_wall_aim(camera)

            if pygame.mouse.get_pressed()[0]:
                if self.wall_aim_vec.length() > 5:
                    self.velocity = self.wall_aim_vec.normalize() * self.wall_boost_power
                    self.skip_gravity_frames = 1
                self.on_wall = False

            self.set_animation()
            self.update_animation()
            return

        # ===== NORMAL INPUT =====

        self.velocity.x = 0

        if keys[pygame.K_a]:
            self.velocity.x -= self.speed
            self.facing_right = False
        if keys[pygame.K_d]:
            self.velocity.x += self.speed
            self.facing_right = True

        if keys[pygame.K_s]:
            self.upAttack = False
        elif keys[pygame.K_w]:
            self.upAttack = True
        else:
            self.upAttack = None

        if keys[pygame.K_SPACE] and self.on_ground:
            self.velocity.y = -self.jump_power
            self.on_ground = False

        # ---- attacks (unchanged) ----
        if self.left_clicked() and self.attackCooldown == self.attackCooldownMax:
            self.attackCooldown = 0
            if self.upAttack != None:
                if self.upAttack:
                    self.attackRect = pygame.Rect(self.x, self.y - self.attackSize, 64, self.attackSize)
                else:
                    self.attackRect = pygame.Rect(self.x, self.y + 64, 64, self.attackSize)
            else:
                if self.facing_right:
                    self.attackRect = pygame.Rect(self.x+64, self.y, self.attackSize, 64)
                else:
                    self.attackRect = pygame.Rect(self.x - self.attackSize, self.y, self.attackSize, 64)
        else:
            self.attackRect = None

        # ---- gravity with boost protection ----
        if self.skip_gravity_frames > 0:
            self.skip_gravity_frames -= 1
        else:
            self.velocity.y += self.gravity * dt
            if self.velocity.y > 2000:
                self.velocity.y = 2000

        self.move(dt, tiles)

        self.set_animation()
        self.update_animation()

        if self.on_ground and self.ground_tile != None:
            if tiles['layer_0'][self.ground_tile].type == 5:
                tiles['layer_0'][self.ground_tile].timer -= 1
                if tiles['layer_0'][self.ground_tile].timer <= 0:
                    self.on_ground = False
                    self.ground_tile = None

    # -----------------------------------------------------

    # ✅ YOUR ORIGINAL MOVE LOGIC + WALL STICK HOOK
    def move(self, dt, tiles):
        self.x += self.velocity.x * dt
        self.rect.x = int(self.x)

        for tile in tiles[f'layer_{self.layer}']:
            if not tile.collideable:
                continue
            if self.rect.colliderect(tile.rect):

                if self.velocity.x > 0:
                    self.rect.right = tile.rect.left
                    self.wall_dir = 1
                    self.on_wall = True

                elif self.velocity.x < 0:
                    self.rect.left = tile.rect.right
                    self.wall_dir = -1
                    self.on_wall = True

                if self.on_wall:
                    self.wall_stick_pos = pygame.Vector2(self.rect.topleft)
                    self.velocity.xy = (0, 0)

                self.x = self.rect.x

        self.y += self.velocity.y * dt
        self.rect.y = int(self.y)

        self.on_ground = False

        for num, tile in enumerate(tiles[f'layer_{self.layer}']):
            if not tile.collideable:
                continue

            if self.rect.colliderect(tile.rect):
                if self.velocity.y > 0:
                    self.rect.bottom = tile.rect.top
                    self.y = self.rect.y
                    self.velocity.y = 0
                    self.on_ground = True
                    self.ground_tile = num

                elif self.velocity.y < 0:
                    self.rect.top = tile.rect.bottom
                    self.y = self.rect.y
                    self.velocity.y = 0

        if not self.on_ground:
            for num, tile in enumerate(tiles[f'layer_{self.layer}']):
                if not tile.collideable:
                    continue

                if (self.rect.bottom >= tile.rect.top - 2 and
                    self.rect.bottom <= tile.rect.top + 2 and
                    self.rect.right > tile.rect.left + 2 and
                    self.rect.left < tile.rect.right - 2):

                    self.on_ground = True
                    self.rect.bottom = tile.rect.top
                    self.y = self.rect.y
                    self.velocity.y = 0
                    self.ground_tile = num
                    break

    # -----------------------------------------------------

    def draw_wall_aim(self, surf, camera):
        if not self.on_wall:
            return

        center = (self.rect.centerx - camera[0], self.rect.centery - camera[1])

        pygame.draw.circle(surf, (200,200,255), center, self.wall_boost_radius, 2)

        end = (center[0] + self.wall_aim_vec.x, center[1] + self.wall_aim_vec.y)
        pygame.draw.line(surf, (200,200,255), center, end, 2)

    # -----------------------------------------------------

    def draw(self, surf, camera):
        frame_list = self.animations[self.current_animation]
        frame = frame_list[int(self.frame_index)]

        frame_draw = frame if not self.facing_right else pygame.transform.flip(frame, True, False)
        surf.blit(frame_draw, (self.rect.x - camera[0], self.rect.y - camera[1]))

        if self.attackRect:
            pygame.draw.rect(surf, (255,0,0), self.attackRect.move(-camera[0],-camera[1]), 2)

        self.draw_wall_aim(surf, camera)

        return {}
