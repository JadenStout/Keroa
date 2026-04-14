import utils
import pygame
from effects import *

# ----------------------------------------------- This is self explanatory but it is the player -------
class Player:
    def __init__(self, pos, size, sprite_sheet, health_sheet, window_size, sounds):
        self.x, self.y = pos
        self.width, self.height = size

        self.hitboxOffset = 15
        self.rect = pygame.Rect(self.x + self.hitboxOffset, self.y, self.width - (self.hitboxOffset*2), self.height)
        self.velocity = pygame.Vector2(0, 0)

        self.speed = 300
        self.gravity = 2000
        self.jump_power = 800

        self.on_ground = False
        self.facing_right = True
        self.layer = 0

        self.health = 0

        self.sounds = sounds
        self.currentGrassSound = None

        # frame size, length, speed
        self.animations_info = {
            "idle": [[64,64],5,0.12],
            "running": [[64,64],10,0.12],
            "jumping": [[64,64],4,0.17],
            "onWall": [[64,64],1,0.12],
            "respawn": [[64, 64], 23, 0.25],
        }
        
        self.health_info = {
            "alive": [[115, 110], 1, 0.12],
            "dead": [[115, 110], 1, 0.12],
        }

        self.animations = utils.get_sprites(sprite_sheet, self.animations_info)
        self.animations["dead"] = [self.animations["respawn"][0]]
        self.animations_info["dead"] = [[64,64], 1, 0.12]
        self.startDelay = 200 # - may be removed later for a tutorial completion? Or beggining story
        self.hearts = utils.get_sprites(health_sheet, self.health_info)
        
        self.currentAttackAnimation = "handLeft"
        self.current_animation = "dead"
        self.frame_index = 0

        self.debug = False
        self.ground_tile = None
        self.jumpWasDown = False
        self.mouseWasPressed = False

        self.attackRect = None
        self.attackCooldown = 30
        self.attackCooldownMax = 30
        self.upAttack = None
        self.attackSize = 96
        self.weapon_frame_index = 0

        self.attackAnimations = utils.get_sprites(
            pygame.image.load(utils.resource_path(f"assets\playerHands.png")).convert_alpha(),
            {
                "handLeft": [[90, 73], 7, 0.15],
                "handRight": [[90, 73], 7, 0.15],
                "handDown": [[49, 81], 5, 0.15],
                "handUp": [[46, 98], 5, 0.15],
            }
        )

        self.wallStick = False
        self.grip = False
        self.wallNormal = 0
        self.wallPos = [0, 0]
        self.boostVelocity = pygame.Vector2(0, 0)
        self.boostPower = 1000   # was 600 (too weak)
        self.boostDecay = 8.0    # used in dt formula
        self.lastWallJumped = None

        self.inventory = {
            "active slot": 0,
            "secondary slot": 0 
        }

        self.spacing = 150
        self.maxHealth = 1
        self.window_size = window_size

        self.health_images = []

        self.emitter = Emitter(0.1)
        self.sparks = []
        self.emitter.state = "dirt"

        for i in range(self.maxHealth):
            heart_image = self.hearts['alive'][0] if i < self.health else self.hearts['dead'][0]
            self.health_images.append([heart_image.copy(), ((self.window_size[0]//2 + heart_image.get_width()//2 + heart_image.get_width()) - (i * self.spacing) - 10, self.window_size[1] - heart_image.get_height() - 10)])

        self.fontBack = pygame.font.Font(utils.resource_path("assets/Ghostmeat Back.otf"), 64)
        self.fontFront = pygame.font.Font(utils.resource_path("assets/Ghostmeat Front.otf"), 64)
        self.tutorialIndex = 0
        self.keyDelay = 20

        self.windPfp = pygame.image.load(utils.resource_path("assets/windPfp.png")).convert_alpha()

        self.tutorialTextKeyboard = {
            0 : [self.fontBack.render("press A to move Left (e)", True, (0,0,0)), self.fontFront.render("press A to move Left (e)", True, (255,255,255))],
            1 : [self.fontBack.render("press D to move Right (e)", True, (0,0,0)), self.fontFront.render("press D to move Right (e)", True, (255,255,255))],
            2 : [self.fontBack.render("press SPACE to jump (e)", True, (0,0,0)), self.fontFront.render("press SPACE to jump (e)", True, (255,255,255))],
            3 : [self.fontBack.render("Right Click to grab on walls (e)", True, (0,0,0)), self.fontFront.render("Right Click to grab on walls (e)", True, (255,255,255))],
            4 : [self.fontBack.render("Left Click to grab (e)", True, (0,0,0)), self.fontFront.render("Left Click to grab (e)LMB grab. (e)", True, (255,255, 255))],
        }
        self.tutorialTextController = {
            0 : [self.fontBack.render("Use the left joystick to move left and right (A)", True, (0,0,0), None, self.window_size[0] - 200), self.fontFront.render("Use the left joystick to move left and right (A)", True, (255,255,255), None, self.window_size[0] - 200)],
            1 : [self.fontBack.render("Press A to Jump (A)", True, (0,0,0)), self.fontFront.render("Press A to Jump (A)", True, (255,255,255))],
            2 : [self.fontBack.render("Use RB to grab on walls (A)", True, (0,0,0)), self.fontFront.render("Use RB to grab on walls (A)", True, (255,255,255))],
            3 : [self.fontBack.render("Use RT to grab (A)", True, (0,0,0)), self.fontFront.render("Use RT to grab (A)", True, (255,255,255))],
        }

        self.spawnKey = 0
        self.spawnLevel = "level0"
        self.spawnOrientation = [False, False, False, False]
        self.spawn = False
        self.spawnDelay = 30

        self.deathTimer = 0

        self.show_map = False

        self.showHitbox = False

    def enter_wall_stick(self, normal):
        if self.on_ground:
            return

        # Prevent grabbing the same wall again
        if self.lastWallJumped == normal:
            return

        self.wallStick = True
        self.wallNormal = normal
        self.velocity.xy = (0,0)
        self.jumpWasDown = True

    def update_animation(self):
        info = self.animations_info[self.current_animation]
        frame_speed = info[2]
        frame_count = info[1]

        if self.current_animation == "dead":
            if self.startDelay > 0:
                self.startDelay -= 1
            elif self.startDelay == 0:
                self.current_animation = "respawn"
                self.frame_index = 0
                self.startDelay -= 1
                self.health = 1

        self.frame_index += frame_speed
        if self.frame_index >= frame_count:
            if self.current_animation == "respawn":
                self.current_animation = "idle"
                self.update_health()
            self.frame_index = 0

    def set_animation(self):
        if self.health == 0:
            self.current_animation = "dead"
        elif not self.current_animation == "respawn":
            if not self.on_ground:
                self.current_animation = "jumping"
            elif self.velocity.x == 0:
                self.current_animation = "idle"
            else:
                self.current_animation = "running"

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
    
    def left_trigger(self, controller):
        pressed = controller.get_axis(5)
        if pressed > 0 and not self.mouseWasPressed:
            self.mouseWasPressed = True
            return True

        if pressed < 0:
            if self.attackCooldown < self.attackCooldownMax:
                self.attackCooldown += 1
            self.mouseWasPressed = False

        return False

    def draw_health(self, surf):
        for heart in self.health_images:
            surf.blit(heart[0], heart[1])
        pass

    def draw_ui(self, surf, controller):
        pass

    def update_health(self):
        self.health_images = []
        for i in range(self.maxHealth):
            heart_image = self.hearts['alive'][0] if i < self.health else self.hearts['dead'][0]
            self.health_images.append([heart_image.copy(), ((self.window_size[0]//2 + heart_image.get_width()//2 + heart_image.get_width()) - (i * self.spacing) - 10, self.window_size[1] - heart_image.get_height() - 10)])

    def update_sounds(self, jump_down, jump_pressed):
        if self.current_animation == "running":

            # If no sound is playing OR the previous sound finished
            if self.currentGrassSound is None or not self.currentGrassSound.get_busy():

                sound = self.sounds["grass_walk"][utils.random.randint(0, 2)]
                self.currentGrassSound = sound.play()

        else:
            if self.currentGrassSound != None:
                self.currentGrassSound.stop()
            self.currentGrassSound = None
        if jump_down:
            if self.on_ground:
                for sound in self.sounds["jump"]:
                    sound.stop()
                self.sounds["jump"][utils.random.randint(0,3)].play()
        if self.jump_pressed:
            if self.wallStick:
                for sound in self.sounds["wall_jump"]:
                    sound.stop()
                self.sounds["wall_jump"][utils.random.randint(0,3)].play()

    def update(self, dt, keys, tiles, controller, mouse, camera):
        if controller != None:
            jump_down = controller.get_button(0)
            self.show_map = controller.get_button(6)
        else:
            jump_down = keys[pygame.K_SPACE]

        self.jump_pressed = jump_down and not self.jumpWasDown
        self.jumpWasDown = jump_down
        self.update_sounds(jump_down, self.jump_pressed)
        
        if self.spawnDelay >= 0:
            self.spawnDelay -= 1

        if self.health <= 0 and self.spawnDelay <= 0:
            self.deathTimer += 1
        else:
            self.deathTimer = 0

        if self.debug:
            self.velocity.xy = (0, 0)

            if keys[pygame.K_a]:
                self.velocity.x = -self.speed
                self.facing_right = False
            if keys[pygame.K_d]:
                self.velocity.x = self.speed
                self.facing_right = True
            if keys[pygame.K_SPACE]:
                self.velocity.y = -self.speed
            if keys[pygame.K_w]:
                self.velocity.y = -self.speed
            if keys[pygame.K_s]:
                self.velocity.y = self.speed

            self.move(dt, tiles)

            if self.velocity.length_squared() == 0:
                self.current_animation = "idle"
            else:
                self.current_animation = "running"

            self.update_animation()
            return

        if self.wallStick:
            self.velocity.xy = (0, 0)  # stop movement while stuck
            self.on_ground = False

            # face away from wall
            self.facing_right = self.wallNormal < 0

            # snap vertically to tile grid (your existing logic)
            self.rect.centery = (self.rect.centery // 64) * 64 + 64 // 2
            if self.rect.top < self.wallPos[0]:
                self.rect.centery = (self.rect.centery // 64) * 64 + 64 // 2 + 64
            if self.rect.bottom > self.wallPos[1]:
                self.rect.centery = (self.rect.centery // 64) * 64 + 64 // 2 - 64
            
            if not self.facing_right:
                self.x = self.rect.left - (self.hitboxOffset * 2)
            else:
                self.x = self.rect.left

            self.y = self.rect.top

            # --- MOUSE BOOST LOGIC ---

            if self.jump_pressed:
                # Player center in world space
                player_center = pygame.Vector2(self.rect.centerx, self.rect.centery)

                # Direction from player to mouse
                self.emitter.particles = []
                self.emitter.state = "clouds"
                self.emitter.cloud_pos = [self.rect.centerx, self.rect.bottom]

                if self.facing_right:
                    self.emitter.make_clouds("right", [self.rect.left, self.rect.bottom])
                    direction = pygame.Vector2(player_center.x + 128, player_center.y - 256) - player_center
                else:
                    self.emitter.make_clouds("left", [self.rect.right, self.rect.bottom])
                    direction = pygame.Vector2(player_center.x - 128, player_center.y - 256) - player_center

                # Prevent zero-length vector crash
                if direction.length_squared() > 0:
                    direction = direction.normalize()
                else:
                    direction = pygame.Vector2(0, -1)
        
                self.boostVelocity = direction * self.boostPower
                self.boostVelocity.x = 0.1
                self.boostVelocity.y *= 0.9
                self.velocity.y = self.boostVelocity.y  # immediate vertical impulse
                self.boostVelocity.y = 0

                # Exit wall stick so physics resumes
                self.lastWallJumped = self.wallNormal
                self.wallStick = False

            self.current_animation = "onWall"
            self.update_animation()
            return

        self.velocity.x = 0
        
        if controller == None:
            if self.current_animation != "respawn" and self.current_animation != "dead":
                self.grip = pygame.mouse.get_pressed()[2]

                if keys[pygame.K_SPACE] and self.on_ground:
                    self.emitter.particles = []
                    self.emitter.state = "clouds"
                    self.emitter.cloud_pos = [self.rect.centerx, self.rect.bottom]
                    self.emitter.make_clouds("down", [self.rect.centerx, self.rect.bottom])

                    self.velocity.y = -self.jump_power
                    self.on_ground = False
                elif keys[pygame.K_a]:
                    try:
                        if self.ground_tile != None:
                            if self.on_ground and tiles['layer_0'][self.ground_tile].type == 0:
                                self.emitter.state = "dirt"
                                self.emitter.make_dirt([self.rect.left+15, self.rect.bottom])
                    except:
                        pass
                    self.velocity.x -= self.speed
                    self.facing_right = False
                elif keys[pygame.K_d]:
                    try:
                        if self.ground_tile != None:
                            if self.on_ground and tiles['layer_0'][self.ground_tile].type == 0:
                                self.emitter.state = "dirt"
                                self.emitter.make_dirt([self.rect.right-15, self.rect.bottom])
                    except:
                        pass
                    self.velocity.x += self.speed
                    self.facing_right = True
                
                if keys[pygame.K_s]:
                    self.upAttack = False
                elif keys[pygame.K_w]:
                    self.upAttack = True
                else:
                    self.upAttack = None

                if self.left_clicked() and self.attackCooldown == self.attackCooldownMax and self.attackRect is None:
                    self.attackCooldown = 0
                    self.weapon_frame_index = 0
                    if self.upAttack != None:
                        if self.upAttack:
                            self.attackRect = pygame.Rect(self.x, self.y - self.attackSize, 32, self.attackSize)
                            self.currentAttackAnimation = "handUp"
                        if not self.upAttack:
                            self.attackRect = pygame.Rect(self.x, self.y + 32, 32, 200)
                            self.currentAttackAnimation = "handDown"
                    else:
                        if self.facing_right:
                            self.attackRect = pygame.Rect(self.x + 64 - self.hitboxOffset, self.rect.centery - 16, self.attackSize, 32)
                            self.currentAttackAnimation = "handRight"
                        if not self.facing_right:
                            self.attackRect = pygame.Rect(self.x + self.hitboxOffset - self.attackSize, self.rect.centery - 16, self.attackSize, 32)
                            self.currentAttackAnimation = "handLeft"
        else:
            if self.current_animation != "respawn" and self.current_animation != "dead":
                self.grip = controller.get_button(5)

                # --- JUMP (add clouds like keyboard) ---
                if self.jump_pressed and self.on_ground and not self.keyDelay > 0:
                    self.keyDelay = 10

                    # particles
                    self.emitter.particles = []
                    self.emitter.state = "clouds"
                    self.emitter.cloud_pos = [self.rect.centerx, self.rect.bottom]
                    self.emitter.make_clouds("down", [self.rect.centerx, self.rect.bottom])

                    self.velocity.y = -self.jump_power
                    self.on_ground = False

                axisX = controller.get_axis(0)
                deadzoneX = 0.2
                deadzoneY = 0.5

                # --- MOVEMENT (add dirt particles like keyboard) ---
                if abs(axisX) < deadzoneX:
                    self.velocity.x = 0
                else:
                    self.velocity.x = axisX * self.speed

                    if axisX < 0:
                        self.facing_right = False

                        try:
                            if self.ground_tile != None:
                                if self.on_ground and tiles['layer_0'][self.ground_tile].type == 0:
                                    self.emitter.state = "dirt"
                                    self.emitter.make_dirt([self.rect.left+15, self.rect.bottom])
                        except:
                            pass

                    else:
                        self.facing_right = True

                        try:
                            if self.ground_tile != None:
                                if self.on_ground and tiles['layer_0'][self.ground_tile].type == 0:
                                    self.emitter.state = "dirt"
                                    self.emitter.make_dirt([self.rect.right-15, self.rect.bottom])
                        except:
                            pass

                axisY = controller.get_axis(1)

                if abs(axisY) > deadzoneY:
                    if axisY > 0:
                        self.upAttack = False
                    elif axisY < 0:
                        self.upAttack = True
                else:
                    self.upAttack = None

                # --- ATTACK (unchanged) ---
                if self.left_trigger(controller) and self.attackCooldown == self.attackCooldownMax and self.attackRect is None:
                    controller.rumble(10, 20, 100)
                    self.attackCooldown = 0
                    self.weapon_frame_index = 0

                    if self.upAttack != None:
                        if self.upAttack:
                            self.attackRect = pygame.Rect(self.x, self.y - self.attackSize, 32, self.attackSize)
                            self.currentAttackAnimation = "handUp"
                        if not self.upAttack:
                            self.attackRect = pygame.Rect(self.x, self.y + 32, 32, 200)
                            self.currentAttackAnimation = "handDown"
                    else:
                        if self.facing_right:
                            self.attackRect = pygame.Rect(self.x + 64 - self.hitboxOffset, self.rect.centery - 16, self.attackSize, 32)
                            self.currentAttackAnimation = "handRight"
                        if not self.facing_right:
                            self.attackRect = pygame.Rect(self.x + self.hitboxOffset - self.attackSize, self.rect.centery - 16, self.attackSize, 32)
                            self.currentAttackAnimation = "handLeft"

        if self.keyDelay > 0: self.keyDelay -= 1

        if self.tutorialIndex <= 4:
            if controller != None:
                if controller.get_button(0) and self.keyDelay == 0:
                    self.tutorialIndex += 1
                    self.keyDelay = 20
            else:
                if keys[pygame.K_e] and self.keyDelay == 0:
                    self.tutorialIndex += 1
                    self.keyDelay = 20

        self.velocity += self.boostVelocity

        decay = 8.0

        self.boostVelocity.x -= self.boostVelocity.x * (2) * dt
        self.boostVelocity.y -= self.boostVelocity.y * decay * dt

        # Snap to zero to prevent tiny drift
        if abs(self.boostVelocity.x) < 5:
            self.boostVelocity.x = 0
        if abs(self.boostVelocity.y) < 5:
            self.boostVelocity.y = 0

        # Reset boost when grounded (optional but good feel)
        if self.on_ground:
            self.boostVelocity.xy = (0, 0)

        self.velocity.y += self.gravity * dt
        if self.velocity.y > 2000:
            self.velocity.y = 2000
        
        if self.inventory["secondary slot"] != 0:
            self.inventory["secondary slot"].iconPos = [self.x - 8, self.y - 28]
            if not self.facing_right: self.inventory["secondary slot"].pos = [self.x + 28, self.y + 18]
            else: self.inventory["secondary slot"].pos = [self.x + 9, self.y + 18]

            if controller != None:
                if controller.get_button(2):
                    if self.inventory["secondary slot"].level > 0 and self.health != self.maxHealth:
                        self.inventory["secondary slot"].set_display_level(self.inventory["secondary slot"].level - 1)
                        self.inventory["secondary slot"].level -= 1
                        self.health += 1
                        self.update_health()
            else:
                if keys[pygame.K_q]:
                    if self.inventory["secondary slot"].level > 0 and self.health != self.maxHealth:
                        self.inventory["secondary slot"].set_display_level(self.inventory["secondary slot"].level - 1)
                        self.inventory["secondary slot"].level -= 1
                        self.health += 1
                        self.update_health()

        if self.inventory["active slot"] != 0:
            self.inventory["active slot"].iconPos = [self.x - 8, self.y - 28]
            if not self.facing_right:
                self.inventory["active slot"].pos = [self.x+4, self.y + 18]
                self.inventory["active slot"].flipped = True
            else: 
                self.inventory["active slot"].pos = [self.x+4, self.y + 18]
                self.inventory["active slot"].flipped = False

        self.move(dt, tiles)

        self.set_animation()
        self.update_animation()

        if self.on_ground and self.ground_tile != None:
            if tiles['layer_0'][self.ground_tile].type == 78 or tiles['layer_0'][self.ground_tile].type == 79:
                tiles['layer_0'][self.ground_tile].timer -= 1

                if tiles['layer_0'][self.ground_tile].timer <= 0:
                    self.on_ground = False
                    self.ground_tile = None
                
    def move(self, dt, tiles):
        self.x += self.velocity.x * dt
        self.rect.x = int(self.x) + self.hitboxOffset

        if self.debug:
            self.y += self.velocity.y * dt
            self.rect.y = int(self.y)
            return
        
        for tile in tiles[f'layer_{self.layer}']:
            if not tile.collideable:
                continue
            if self.rect.colliderect(tile.rect):
                if self.velocity.x > 0:
                    self.rect.right = tile.rect.left
                    if tile.type == 73 and tile.typeIdentifier == 0:
                        self.spawnOrientation = [False, False, False, True]
                        self.spawnKey = tile.key
                        self.spawnLevel = tile.level
                        self.spawn = True
                    self.wallPos = [tile.rect.top, tile.rect.bottom]
                    if self.grip and not (tile.type == 78 or tile.type == 79):
                        self.enter_wall_stick(1)
                elif self.velocity.x < 0:
                    self.rect.left = tile.rect.right
                    if tile.type == 73 and tile.typeIdentifier == 0:
                        self.spawnOrientation = [False, False, True, False]
                        self.spawnKey = tile.key
                        self.spawnLevel = tile.level
                        self.spawn = True
                    self.wallPos = [tile.rect.top, tile.rect.bottom]
                    if self.grip and not (tile.type == 78 or tile.type == 79):
                        self.enter_wall_stick(-1)
                self.x = self.rect.x - self.hitboxOffset

        self.y += self.velocity.y * dt
        self.rect.y = int(self.y)

        self.on_ground = False

        for num, tile in enumerate(tiles[f'layer_{self.layer}']):
            if not tile.collideable:
                continue

            if self.rect.colliderect(tile.rect):
                if self.velocity.y > 0:  # falling
                    self.emitter.particles = []
                    if self.velocity.y > 900:
                        self.sounds["landing"][0].play()
                    self.rect.bottom = tile.rect.top
                    self.y = self.rect.y
                    self.velocity.y = 0
                    self.lastWallJumped = None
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

                    self.lastWallJumped = None
                    self.on_ground = True
                    self.rect.bottom = tile.rect.top
                    self.y = self.rect.y
                    self.velocity.y = 0
                    self.ground_tile = num
                    break

    def draw(self, surf, camera, controller):
        frame_list = self.animations[self.current_animation]
        frame = frame_list[int(self.frame_index)]
        ui_stacked_items = {}

        maxWeaponFrame = len(self.attackAnimations[self.currentAttackAnimation])

        if self.weapon_frame_index != None:
            self.weapon_frame_index += 0.4

            if self.weapon_frame_index >= maxWeaponFrame:
                self.weapon_frame_index = None    
                self.attackRect = None  

        frame_draw = frame if not self.facing_right else pygame.transform.flip(frame, True, False)

        surf.blit(frame_draw, (self.x - camera[0], self.y - camera[1]))

        if self.current_animation == "respawn" or self.current_animation == "dead":
            self.weapon_frame_index = None
        
        if self.weapon_frame_index != None and self.weapon_frame_index <= maxWeaponFrame and self.attackRect != None:
            spacing = 20
            anim = self.attackAnimations[self.currentAttackAnimation][int(self.weapon_frame_index)]
            if self.currentAttackAnimation == "handUp":
                surf.blit(anim, (self.x - camera[0] + 9, self.rect.top - camera[1] - 98))
            if self.currentAttackAnimation == "handDown":
                surf.blit(anim, (self.x - camera[0] + 8, self.rect.bottom - camera[1]))
            if self.currentAttackAnimation == "handRight":
                surf.blit(anim, (self.rect.right - camera[0] - 20, self.y - camera[1]))
            if self.currentAttackAnimation == "handLeft":
                surf.blit(anim, (self.rect.left - camera[0] - 70, self.y - camera[1]))
        
        if self.showHitbox:
            pygame.draw.rect(surf, (255,0,0), (self.rect.x - camera[0], self.rect.y - camera[1], self.rect.w, self.rect.h), 2)

            if self.attackRect != None:
                pygame.draw.rect(surf, (255,0,0), (self.attackRect.x - camera[0], self.attackRect.y - camera[1], self.attackRect.w, self.attackRect.h), 2)
        
        self.emitter.update(surf, camera)
        if self.emitter.state == "soul" or self.emitter.state == "spark":
            for i, spark in sorted(enumerate(self.sparks), reverse=True):
                if self.emitter.state == "soul":
                    spark.speedRate = 0.2
                    spark.soul = True
                    spark.velocity_adjust(1.2, 1, 7, 2) # soul setting
                    spark.move(0.5)
                else:
                    spark.move(1) 

                spark.draw(surf, camera)

                if not spark.alive:
                    self.sparks.pop(i)

        return  ui_stacked_items