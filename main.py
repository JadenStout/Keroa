import pygame, sys, utils, random, os, math
from player import *
from items import Barrel, Item

class Game():
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        pygame.joystick.init()

        self.controller = utils.test_for_controller()
        self.selectionIndex = 0
        self.axisReady = False
        self.maxButtons = 0
        self.controllerDelay = 0

        self.resolutions = {
            "1080x640": (1080, 640),
            "1280x720": (1280, 720),
            "1600x900": (1600, 900),
            "960x540" : (960, 540),
            "1920x1080": (1920, 1080),
        }

        self.currentResolution = "960x540"

        self.screenWidth, self.screenHeight = (1920, 1080)

        self.gameWidth  = self.resolutions[self.currentResolution][0]
        self.gameHeight = self.resolutions[self.currentResolution][1]

        self.window = pygame.display.set_mode((self.screenWidth, self.screenHeight), pygame.NOFRAME)
        pygame.display.set_caption("Keroa: Echoes of the Fen")
        pygame.mouse.set_visible(False)

        self.gameSurface = pygame.Surface((self.gameWidth, self.gameHeight))
        self.clock = pygame.time.Clock()
        self.clicking = False
        
        self.scaleX = self.screenWidth  / self.gameWidth
        self.scaleY = self.screenHeight / self.gameHeight

        self.sounds = {
            "grass_walk": [
                pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_walk/0.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_walk/1.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_walk/2.wav")),
            ],
            "jump": [
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/0.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/1.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/2.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/3.wav")),
            ],
            "wall_jump": [
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/0.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/1.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/2.wav")),
                pygame.mixer.Sound(utils.resource_path("assets/sounds/jump/3.wav")),
            ],
            "landing": [
                pygame.mixer.Sound(utils.resource_path("assets/sounds/grass_land_hard/0.wav"))
            ],
            "spawn": [
                pygame.mixer.Sound(utils.resource_path("assets/sounds/spawn_sound/0.wav"))
            ],
            "pick_up": [
                pygame.mixer.Sound(utils.resource_path("assets/sounds/pick_up/0.wav"))
            ]
        }

        self.playerSpriteSheet = pygame.image.load(utils.resource_path('assets/Player.png')).convert_alpha()
        self.healthSheet = pygame.image.load(utils.resource_path('assets/Heart.png')).convert_alpha()
        self.splashScreenBack = pygame.image.load(utils.resource_path('assets/splashScreenBackBlurred.png')).convert_alpha()
        self.player = Player((200, 200), (64, 64), self.playerSpriteSheet, self.healthSheet, [self.screenWidth, self.screenHeight], self.sounds)

        self.camera = [0, 0]
        self.running = True

        self.image_types = {
            0: [6, 7],
            1: [0, 1]
        }

        self.extraTypeInfo = {
            0: {
                6: {
                    "idle": [[64, 128], 1, 0.12],
                    "closing": [[64, 128], 16, 0.2],
                    "closed": [[64, 128], 1, 0.12]
                },
                7: {
                    "idle": [[64, 64], 1, 0.12],
                    "closing": [[64, 64], 10, 0.2],
                    "closed": [[64, 64], 1, 0.12]
                },
                73: {
                    "idle": [[64, 128], 1, 0.2]
                },
                74: {
                    "playing": [[64, 64], 14, 0.12],
                    "idle": [[64, 64], 1, 0.2],
                },
                75: {
                    "playing": [[64, 64], 14, 0.12],
                    "idle": [[64, 64], 1, 0.2],
                },
                76: {
                    "playing": [[64, 64], 13, 0.12],
                    "idle": [[64, 64], 1, 0.2],
                },
                77: {
                    "playing": [[64, 64], 13, 0.12],
                    "idle": [[64, 64], 1, 0.2],
                },
                78: {
                    "idle": [[64, 64], 1, 0.12],
                    "clear": [[64, 64], 1, 0.2],
                },
                79: {
                    "idle": [[64, 64], 1, 0.12],
                    "clear": [[64, 64], 1, 0.2],
                },
            },
            1: {
                0: {
                    "idle": [[128, 128], 1, 0.12],
                },
                1: {
                    "idle": [[97, 92], 1, 0.12],
                    "blink": [[97, 92], 4, 0.12]
                },
                2: {
                    "idle": [[67, 53], 1, 0.12],
                    "charging": [[67, 53], 7, 0.15],
                    "dying": [[67, 53], 5, 0.12],
                    "dead": [[67, 53], 5, 0.12],
                },
                3: {
                    "idle": [[64, 128], 1, 0.12],
                },
            }
        }

        self.types = {
            0: { # - Blocks -
                0: (10, 15, 12), # old - 15, 19, 19
                1: (50, 50, 50),
                2: (60, 60, 60),
                3: (150, 20, 20),
                4: (20, 20, 150),
                5: (78, 185, 101),
                6: [pygame.image.load(utils.resource_path('assets/0/6.png')).convert_alpha().subsurface((0, 0, 64, 128))],
                7: [pygame.image.load(utils.resource_path('assets/0/7.png')).convert_alpha().subsurface((0, 0, 64, 64))],
                8: (34, 32, 52),
                72: (22, 20, 40),
                73: [pygame.image.load(utils.resource_path('assets/0/73.png')).convert_alpha()],
                78: [pygame.image.load(utils.resource_path('assets/0/78.png')).convert_alpha().subsurface((0, 0, 64, 64))],
                79: [pygame.image.load(utils.resource_path('assets/0/79.png')).convert_alpha().subsurface((0, 0, 64, 64))],
            },
            1: { # - Entities -
                0: [pygame.image.load(utils.resource_path('assets/1/0.png')).convert_alpha()],
                1: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/1.png')).convert_alpha(), self.extraTypeInfo[1][1])["idle"][0]],
                2: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/2.png')).convert_alpha(), self.extraTypeInfo[1][2])["idle"][0]],
                3: [utils.get_sprites(pygame.image.load(utils.resource_path('assets/1/3.png')).convert_alpha(), self.extraTypeInfo[1][3])["idle"][0]],
            }
        }

        for num in range(9, 72):
            if num not in [42, 43, 44, 45, 46, 47, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62]:
                self.types[0][num] = [pygame.image.load(utils.resource_path('assets/0/'+ str(num) + '.png')).convert_alpha()]
                if num == 48:
                    self.extraTypeInfo[0][num] = {"idle": [[462, 597], 1, 0.12]}
                elif num == 49:
                    self.extraTypeInfo[0][num] = {"idle": [[694, 440], 1, 0.12]}
                elif num == 50:
                    self.extraTypeInfo[0][num] = {"idle": [[1050, 588], 1, 0.12]}
                else:
                    self.extraTypeInfo[0][num] = {"idle": [[64, 64], 1, 0.12]}
                self.image_types[0].append(num)
        
        for num in range(80, 83):
            self.types[0][num] = [pygame.image.load(utils.resource_path('assets/0/'+ str(num) + '.png')).convert_alpha()]
            self.extraTypeInfo[0][num] = {"idle": [[64, 64], 1, 0.12]}
            self.image_types[0].append(num)

        self.layer_speeds = {
            -7: 0,
            -6: 0.2,
            -5: 0.5,
            -4: 0.5,
            -3: 0.6,
            -2: 0.98,
            -1: 1.0,
            0: 1.0,
            1: 1.0,
            2: 1.0,
            3: 1.35,
        }

        self.ui_stack = {}
        
        self.static_tiles = {}
        self.layer_cache = {}

        self.blur_rect = pygame.Rect(0,0,self.gameWidth,self.gameHeight)

        self.currentMapIndex = 0
        maps_path = utils.resource_path("maps")
        self.map_files = [f for f in os.listdir(maps_path) if f.endswith(".txt")]
        self.map_files.sort()

        self.darkness_level = 180
        self.light_partitions = 10
        self.light_radius = 1200
        self.darkness = utils.darkness((self.gameSurface.width, self.gameSurface.height), alpha=self.darkness_level)
        self.player_light = utils.light(pos=(0, 0), radius=self.light_radius, partitions=self.light_partitions)
        self.lightingEnabled = True

        self.state = "MainMenuState"

        self.fonts = {
            "TitleBack": pygame.font.Font(utils.resource_path("assets/Ghostmeat Back.otf"), 256),
            "TitleCaptionBack": pygame.font.Font(utils.resource_path("assets/Ghostmeat Back.otf"), 128),
            "MenuHeaderBack": pygame.font.Font(utils.resource_path("assets/Ghostmeat Back.otf"), 64),
            "MenuSubBack": pygame.font.Font(utils.resource_path("assets/Ghostmeat Back.otf"), 24),
            "TitleFront": pygame.font.Font(utils.resource_path("assets/Ghostmeat Front.otf"), 256),
            "TitleCaptionFront": pygame.font.Font(utils.resource_path("assets/Ghostmeat Front.otf"), 128),
            "MenuHeaderFront": pygame.font.Font(utils.resource_path("assets/Ghostmeat Front.otf"), 64),
            "MenuSubFront": pygame.font.Font(utils.resource_path("assets/Ghostmeat Front.otf"), 24),
            "Title": pygame.font.Font(utils.resource_path("assets/Ghostmeat.otf"), 256),
            "TitleCaption": pygame.font.Font(utils.resource_path("assets/Ghostmeat.otf"), 128),
            "MenuHeader": pygame.font.Font(utils.resource_path("assets/Ghostmeat.otf"), 64),
            "MenuSub": pygame.font.Font(utils.resource_path("assets/Ghostmeat.otf"), 24),
        }

        # text, position, size
        self.text = {
            "MainMenuState": {
                "devNameBack": [self.fonts["MenuSubBack"].render("Game made by Jaden Stout-Reason", True, (0,0,0)),
                    (self.window.get_width() - self.fonts["MenuSubBack"].render("Game made by Jaden Stout-Reason", True, (255,255,255)).get_width(),
                    self.window.get_height() - self.fonts["MenuSubBack"].render("Game made by Jaden Stout-Reason", True, (255,255,255)).get_height())],
                "devNameFront": [self.fonts["MenuSubFront"].render("Game made by Jaden Stout-Reason", True, (255,255,255)),
                    (self.window.get_width() - self.fonts["MenuSubFront"].render("Game made by Jaden Stout-Reason", True, (255,255,255)).get_width(),
                    self.window.get_height() - self.fonts["MenuSubFront"].render("Game made by Jaden Stout-Reason", True, (255,255,255)).get_height())],

                "gameNameBack": [self.fonts["TitleBack"].render("Keroa", True, (0,0,0)),
                             (self.window.get_width()/2 - self.fonts["TitleBack"].render("Keroa", True, (255,255,255)).get_width()/2,
                              100)],
                "gameNameFront": [self.fonts["TitleFront"].render("Keroa", True, (255,255,255)),
                             (self.window.get_width()/2 - self.fonts["TitleFront"].render("Keroa", True, (255,255,255)).get_width()/2,
                              100)],
                "gameCaptionBack": [self.fonts["MenuHeaderBack"].render("Wymere's Liberation", True, (0,0,0)),
                             (self.window.get_width()/2 - self.fonts["MenuHeaderBack"].render("Wymere's Liberation", True, (255,255,255)).get_width()/2,
                              80 + self.fonts["Title"].render("Keroa", True, (255,255,255)).get_height())],
                "gameCaptionFront": [self.fonts["MenuHeaderFront"].render("Wymere's Liberation", True, (255,255,255)),
                             (self.window.get_width()/2 - self.fonts["MenuHeaderFront"].render("Wymere's Liberation", True, (255,255,255)).get_width()/2,
                              80 + self.fonts["Title"].render("Keroa", True, (255,255,255)).get_height())]
            },
            
            "SettingState": {
                "Options": [self.fonts["MenuHeader"].render("Settings", True, (255,255,255)),
                    (self.window.get_width()/2 - self.fonts["MenuHeader"].render("Settings", True, (255,255,255)).get_width()/2,
                    200)],
                "lighting": [self.fonts["MenuSub"].render("lighting:", True, (255,255,255)),
                    (self.window.get_width()/3.5,
                    self.window.get_height()/16*5)],
            }
        }

        self.buttons = {
            "MainMenuState" : {
                "playButton": utils.Button(
                    (self.window.get_width()/2 - 100, self.window.get_height()/2 - 25),
                    (200, 50), (143, 245, 180),
                    "Singleplayer",
                    (1, 1), True),

                "settingsButton": utils.Button(
                    (self.window.get_width()/2 - 60, self.window.get_height()/2 + 40),
                    (120, 40),
                    (100,100,100),
                    "Settings",
                    (1, 1), True),

                "leaderBoardButton": utils.Button(
                    (self.window.get_width()/2 - 60, self.window.get_height()/2 + 100),
                    (120, 40), (100, 100, 100),
                    "LeaderBoard",
                    (1, 1), True),
                
                "quitButton": utils.Button(
                    (self.window.get_width()/2 - 60, self.window.get_height()/2 + 160),
                    (120, 40), (100,100,100),
                    "Quit Game",
                    (1, 1), True)
            },

            "SettingState" : {
                "backButton": utils.Button(
                    (20, 20),
                    (100, 40),
                    (140,100,100),
                    "back",
                    (1, 1), True),
                "lighting": utils.Button(
                    (self.window.get_width()/1.5, self.window.get_height()/16*5),
                    (225, 40),
                    (20,20,20),
                    "lighting Enabled?",
                    (1, 1), True),
            },

            "LeaderBoardState" : {
                "backButton": utils.Button(
                    (20, 20),
                    (100, 40),
                    (140,100,100),
                    "back",
                    (1, 1), True),
            },

            "TheEndState" : {
                "mainMenu": utils.Button(
                    (100, 20),
                    (self.window.get_width()/2, self.window.get_height()/2),
                    (140,100,100),
                    "main menu",
                    (1, 1), True),
            },
            
            "InGameStateSettings" : {
                "continueButton": utils.Button(
                (self.window.get_width()/2 - 100, self.window.get_height()/2 - 25),
                (200, 50), (143, 245, 180),
                "Continue",
                (1, 1), True),
                "exitButton": utils.Button(
                (self.window.get_width()/2 - 100, self.window.get_height()/2 + 40),
                (200, 50), (143, 245, 180),
                "Exit to Menu",
                (1, 1), True),
            },
        
            "WorldSelectionState" : {
                "level0" : utils.Button(
                    (self.window.get_width()/2 - 100, (0 + 1) * 100),
                    (200, 50),
                    (143, 245, 180),
                    "World 0",
                    (1, 1),
                    True
                )
            },
        }

        self.updateRain = True
        self.rainTimer = 0
        self.rainLength = 100
        self.rainChance = 0

        self.itemInfo = {
            "barrel": [
                "Barrel", 
                {
                    0: [[32, 39], 1, 0.12],
                    1: [[32, 39], 1, 0.2],
                    2: [[32, 39], 1, 0.12],
                    3: [[32, 39], 1, 0.12],
                    "icon": [[19, 21], 1, 0.12]
                },
                [0,0]
             ]
        }

        self.items = []
        
        self.pickup_delay = 20

        self.sparkEmitter = Emitter(0.1)
        self.sparks = []
        self.sparkEmitter.state = "spark"

        self.rainEmitter = Emitter(0.1)
        self.rainEmitter.state = "rain"

        self.screenEmitter = Emitter(0.1)
        self.screenEmitter.state = "start_screen"

        self.cloudImages = []
        self.cloudTypes = 3
        
        for num in range(0, self.cloudTypes):
            self.cloudImages.append(pygame.image.load(utils.resource_path('assets/clouds/'+ str(num) + '.png')).convert_alpha())

        self.cloudManager = utils.CloudManager([-500, 500], self.cloudImages)

        self.stormInfo = {
            "comeIn": [[960, 190], 13, 0.25],
            "comeOut": [[960, 190], 13, 0.25],
            "storm": [[960, 190], 1, 0.25]
        }

        self.stormAnimations = utils.get_sprites(pygame.image.load(utils.resource_path('assets/rainClouds.png')).convert_alpha(), self.stormInfo)

        self.storm = Storm(self.stormAnimations, self.stormInfo)
        self.storm.comeIn()

        self.map = pygame.image.load(utils.resource_path('assets/map.png')).convert_alpha()

        self.map_pos = {
            0: [833, 950],
            1: [833, 950],
            2: [853, 924],
            3: [909, 909],
            4: [953, 882],
            5: [982, 831],
            6: [1025, 817],
            7: [1070, 799],
            8: [1091, 771],
        }

        self.mapMarkerImg = pygame.image.load(utils.resource_path('assets/mapMarker.png')).convert_alpha()
        self.mapMarker = pygame.rect.Rect(0, 0, 31, 27)
        
        self.frontTutorialFront = pygame.font.Font(utils.resource_path("assets/Ghostmeat Front.otf"), 16)
        self.frontTutorialBack = pygame.font.Font(utils.resource_path("assets/Ghostmeat Back.otf"), 16)

        self.tutorial_text = {
            "keyboard": {
                0: [pygame.image.load(utils.resource_path('assets/tutorial/0.png')).convert_alpha(), [-175, 147]],
                1: [pygame.image.load(utils.resource_path('assets/tutorial/4.png')).convert_alpha(), [192, 160]],
                2: [pygame.image.load(utils.resource_path('assets/tutorial/3.png')).convert_alpha(), [1404, 149]],
                3: [self.frontTutorialFront.render("clouds have a timer!", True, (255,255,255)), [1900, 102]],
                4: [self.frontTutorialFront.render("Press T to skip!", True, (255,255,255)), [-205, 97]]
            },
            "controller": {
                0: [pygame.image.load(utils.resource_path('assets/tutorial/1.png')).convert_alpha(), [-135, 127]],
                1: [pygame.image.load(utils.resource_path('assets/tutorial/2.png')).convert_alpha(), [-125, 157]],
                2: [pygame.image.load(utils.resource_path('assets/tutorial/6.png')).convert_alpha(), [192, 160]],
                3: [pygame.image.load(utils.resource_path('assets/tutorial/5.png')).convert_alpha(), [1404, 149]],
                4: [self.frontTutorialFront.render("cloud have a timer!", True, (255,255,255)), [1900, 102]],
                5: [self.frontTutorialFront.render("Press T to skip!", True, (255,255,255)), [-205, 97]]
            }
        }

        self.sky = pygame.image.load(utils.resource_path('assets/sky.png')).convert_alpha()

        self.spam_delay = 0
        self.show_map = False

        self.playerName = "jaden"
        self.leaderBoard = utils.Leaderboard("https://keroa-4e870-default-rtdb.firebaseio.com/", self.playerName, self.controller)
        self.leaderBoard.get_times()

        self.timer = 0
        self.timerRunning = False

        self.littleDudeRotationAngle = 0
        self.mouseImg = pygame.image.load(utils.resource_path('assets/mouseImg.png')).convert_alpha()

        self.tutorialEnabled = True

    def render_timer(self):
        timeImg = self.leaderBoard.font.render((f"{round(self.timer, 2)}s"), True, (255,255,255))
        self.gameSurface.blit(timeImg, (self.gameSurface.get_width()/2 - timeImg.get_width()/2,0))

    def complete_game(self):
        self.state = "TheEndState"
        self.controllerDelay = 30
        self.selectionIndex = 0
        self.leaderBoard.insert_time(self.playerName, self.timer)
        self.leaderBoard.get_times()

    def draw_tutorial_text(self, surf):
        if self.controller != None:
            for textName, text in self.tutorial_text["controller"].items():
                surf.blit(text[0], [text[1][0] - self.camera[0], text[1][1] - self.camera[1]])
        else:
            for textName, text in self.tutorial_text["keyboard"].items():
                surf.blit(text[0], [text[1][0] - self.camera[0], text[1][1] - self.camera[1]])

    def handle_map(self, surf):
        self.mapMarker.centerx = self.map_pos[self.currentMapIndex][0]
        self.mapMarker.centery = self.map_pos[self.currentMapIndex][1]
        surf.blit(self.map, (0,0))
        surf.blit(self.mapMarkerImg, (self.mapMarker.x, self.mapMarker.y))

    def load_level(self, newLevel):
        self.tiles = utils.load_level(self.extraTypeInfo, self.types, utils.resource_path(f"maps/level{self.currentMapIndex}.txt")) #, self.layer_cache, self.static_tiles
        
        if self.currentMapIndex == 1:
            self.items = [
                Barrel(
                    self.itemInfo["barrel"],
                    [720, 295],
                    [32, 39],
                    pygame.image.load(utils.resource_path('assets/items/Barrel.png')).convert_alpha(),
                    self.controller),
                ]
            self.timerRunning = True
            self.timer = 0

        self.sorted_layers = sorted(
            self.tiles.keys(),
            key=lambda l: int(l.split("_")[1])
        )

        for tile in self.tiles['layer_0']:
            if newLevel:
                if tile.type == 73 and tile.typeIdentifier == 0: # up, down, left, right
                    if self.player.spawnOrientation[3] and tile.key == self.player.spawnKey:
                        self.player.x, self.player.y = tile.rect.right+1, tile.rect.bottom - self.player.height
                        self.player.rect.x, self.player.rect.y = tile.rect.right+1, tile.rect.bottom - self.player.height
                    elif self.player.spawnOrientation[2] and tile.key == self.player.spawnKey:
                        self.player.x, self.player.y = tile.rect.x-65, tile.rect.bottom - self.player.height
                        self.player.rect.x, self.player.rect.y = tile.rect.x-65, tile.rect.bottom - self.player.height
            else:
                if tile.type == 0 and tile.typeIdentifier == 1:
                    self.player.x, self.player.y = tile.rect.x, tile.rect.bottom - self.player.height
                    self.player.rect.x, self.player.rect.y = tile.rect.x, tile.rect.bottom - self.player.height

    def respawn(self):
        for tile in self.tiles['layer_0']:
            if tile.type == 0 and tile.typeIdentifier == 1:
                self.player.x, self.player.y = tile.rect.x, tile.rect.bottom - self.player.height
                self.player.rect.x, self.player.rect.y = tile.rect.x, tile.rect.bottom - self.player.height
        self.rainLength = 100
        self.storm.comeIn()
        self.player.current_animation = "respawn"
        self.player.frame_index = 0
        self.player.startDelay -= 1
        self.player.health = 1
        self.player.weapon_frame_index = None
        self.player.attackRect = None

    def pickup_item(self, item, itemSlot):
        if not self.pickup_delay:
            self.sounds["pick_up"][0].stop()
            self.sounds["pick_up"][0].play()
            self.pickup_delay = 20
            if itemSlot == "secondary slot":
                if self.player.inventory["active slot"] != 0:
                    itemOld = self.player.inventory["active slot"]
                    itemOld.pos[1] = self.player.rect.bottom - item.size[1] + 10
                    itemOld.inInventory = False
                    self.player.inventory["active slot"] = 0
                    self.items.append(itemOld)
            if itemSlot == "active slot":
                if self.player.inventory["secondary slot"] != 0:
                    itemOld = self.player.inventory["secondary slot"]
                    itemOld.pos[1] = self.player.rect.bottom - item.size[1] + 10
                    itemOld.inInventory = False
                    self.player.inventory["secondary slot"] = 0
                    self.items.append(itemOld)

            item.inInventory = True
            self.player.inventory[itemSlot] = item
            self.items.remove(item)

    def handle_items(self):
        for item in self.items:
            if item.name == "Barrel":
                itemSlot = "secondary slot"
            else:
                itemSlot = "active slot"
            if self.player.rect.colliderect(item.rangeRect):
                item.inRange = True
                if self.controller != None:
                    if self.controller.get_button(1):
                        self.pickup_item(item, itemSlot)
                else:
                    if pygame.key.get_pressed()[pygame.K_e]:
                        self.pickup_item(item, itemSlot)
            else:
                item.inRange = False
            if not item.inInventory:
                if item.name == "Barrel":
                    self.ui_stack[3] = item.render(self.gameSurface, self.camera, False)

    def get_game_mouse_pos(self):
        mx, my = pygame.mouse.get_pos()
        return mx / self.scaleX, my / self.scaleY

    def draw_image_rect(self, dt, tile, speed):
        if not tile.visible:
            return
        
        if (tile.type == 1 and tile.typeIdentifier == 1):
            tile.update(self.gameSurface, self.camera)
            self.ui_stack[0] = tile.display_text(self.gameWidth, self.gameHeight)
        elif (tile.type == 2 and tile.typeIdentifier == 1):
            tile.mechanics(self.player)
            tile.update(dt, self.gameSurface, self.camera, self.tiles)
            if self.player.attackRect != None and self.player.attackRect.colliderect(tile.rect) and tile.health != 0 and self.player.inventory["secondary slot"] != 0:
                if self.player.inventory["secondary slot"].level > 0:
                    self.player.inventory["secondary slot"].set_display_level(self.player.inventory["secondary slot"].level - 1)
                    self.player.inventory["secondary slot"].level -= 1
                    tile.health = 0
                    self.sparkEmitter.state = "splash"
                    self.sparkEmitter.make_splash([tile.rect.center[0], tile.rect.center[1]])
            elif self.player.rect.colliderect(tile.rect) and tile.health != 0 and (tile.facingRight != self.player.facing_right):
                self.player.health = 0
        elif (tile.type == 3 and tile.typeIdentifier == 1):
            if tile.textCounter == 4:
                self.complete_game()
                tile.textCounter += 1
            tile.update(self.gameSurface, self.camera)
            self.ui_stack[0] = tile.display_text(self.gameWidth, self.gameHeight)

        elif (tile.type == 7 and tile.typeIdentifier == 0):
            tile.update()
            self.gameSurface.blit(tile.frame,
                (tile.rect.x - self.camera[0] * speed,
                tile.rect.y - self.camera[1] * speed))

        elif (tile.type == 6 and tile.typeIdentifier == 0):
            tile.update()
            self.gameSurface.blit(tile.frame,
                (tile.rect.x - self.camera[0] * speed,
                tile.rect.y - self.camera[1] * speed))
            
        elif (tile.type == 73 and tile.typeIdentifier == 0):

            # --- door direction ---
            if not tile.facingRight:
                tile.emitter.doorDirection = "left"
            else:
                tile.emitter.doorDirection = "right"

            # --- distance to door ---
            dx = tile.rect.centerx - self.player.rect.centerx
            dy = tile.rect.centery - self.player.rect.centery
            dist = math.sqrt(dx*dx + dy*dy)

            # --- tuning values ---
            MAX_DIST = 300  # distance where effect fully fades out

            MIN_PARTS = 1
            MAX_PARTS = 10

            MIN_DARK = 180
            MAX_DARK = 255

            # --- normalize (0 far → 1 close) ---
            t = max(0, min(1, 1 - (dist / MAX_DIST)))

            # smoothstep (nice smooth transition)
            t = t * t * (3 - 2 * t)

            # --- interpolate partitions ---
            parts = int(MAX_PARTS - (MAX_PARTS - MIN_PARTS) * t)

            # --- interpolate darkness ---
            darkness_alpha = int(MIN_DARK + (MAX_DARK - MIN_DARK) * t)

            # --- apply darkness (IMPORTANT: don't recreate every frame if possible) ---
            self.darkness.alpha = darkness_alpha

            # --- update light ---
            self.player_light.update(
                pos=(
                    self.player.rect.centerx - self.camera[0],
                    self.player.rect.centery - self.camera[1]
                ),
                radius=120 * parts,
                partitions=parts
            )

            tile.update(self.gameSurface, self.camera)

            # --- door effects ---
            tile.emitter.door()
            tile.emitter.update(self.gameSurface, self.camera)

        elif ((tile.type == 74 or tile.type == 75 or tile.type == 76 or tile.type == 77) and tile.typeIdentifier == 0):
            tile.update()
            self.gameSurface.blit(tile.frame,
                (tile.rect.x - self.camera[0] * speed,
                tile.rect.y - self.camera[1] * speed))
            
        elif ((tile.type == 78 or tile.type == 79) and tile.typeIdentifier == 0):
            tile.update()
            self.gameSurface.blit(tile.frame,
                (tile.rect.x - self.camera[0] * speed,
                tile.rect.y - self.camera[1] * speed))
            
        else:
            self.gameSurface.blit(self.types[tile.typeIdentifier][tile.type][0],
                (tile.rect.x - self.camera[0] * speed,
                tile.rect.y - self.camera[1] * speed))

    def draw_tile_rect(self, tile, speed):
        if (tile.type == 0 and tile.typeIdentifier == 0):
            pass
        else:
            pygame.draw.rect(
                self.gameSurface,
                self.types[tile.typeIdentifier][tile.type],
                (
                    tile.rect.x - self.camera[0] * speed,
                    tile.rect.y - self.camera[1] * speed,
                    tile.rect.w,
                    tile.rect.h
                )
            )

    def handle_specific_tiles(self, layer_name, num, tile):
        if self.spam_delay >= 0:
            self.spam_delay -= 1
        if layer_name == 'layer_0':
            if tile.type == 5 and tile.typeIdentifier == 0: # ------------------------------------------------- Timed Tile ----
                tile.update()
            if tile.type == 1 and tile.typeIdentifier == 1: # ------------------------------------------------- Elder Toad ----
                if self.player.attackRect and self.player.attackRect.colliderect(tile.rect):
                    tile.textCounter += 1
                self.ui_stack[0] = tile.display_text(self.screenWidth, self.screenHeight)
            if tile.type == 3 and tile.typeIdentifier == 1: # ------------------------------------------------- Elder Toad ----
                if self.player.attackRect and self.player.attackRect.colliderect(tile.rect):
                    if self.spam_delay <= 0:
                        tile.textCounter += 1
                        self.spam_delay = 1600
                self.ui_stack[0] = tile.display_text(self.screenWidth, self.screenHeight)
            if tile.type == 7 and tile.typeIdentifier == 0 and self.player.on_ground: # --------------------------------- Lever ----
                if self.player.attackRect and self.player.attackRect.colliderect(tile.rect) and tile.currentAnimation == "idle" :
                    tile.hit()
                    self.tiles['layer_0'][num-1].open()

                    self.sparkEmitter.state = "spark"
                    for num in range(0, 10):
                        if self.player.facing_right:
                            self.sparks.append(Spark([tile.rect.center[0], tile.rect.center[1]], math.radians(random.randint(0, 360)), random.randint(4, 6), (255,255,255), 2))
                        if not self.player.facing_right:
                            self.sparks.append(Spark([tile.rect.center[0], tile.rect.center[1]], math.radians(random.randint(0,360)), random.randint(4, 6), (255,255,255), 2))
                           
            if tile.type == 8 and tile.typeIdentifier == 0: # --------------------------------------------- Breakable Door ----
                if self.player.attackRect and self.player.attackRect.colliderect(tile.rect):
                    tile.hit()

    def handle_specific_tile_graphics(self, dt, tile, speed):
        if tile.type == 8 and tile.typeIdentifier == 0 and (tile.damaged or tile.health <= 0): # - Breakable Door when Hit ----
            pygame.draw.rect(
                self.gameSurface,
                (255, 255, 255),
                (
                    tile.rect.x - self.camera[0] * speed,
                    tile.rect.y - self.camera[1] * speed,
                    tile.rect.w,
                    tile.rect.h
                )
            )
            tile.damaged = False
        else:
            if tile.image_type:
                self.draw_image_rect(dt, tile, speed)
                return
            self.draw_tile_rect(tile, speed)

    def render_static_layer(self, layer_name, speed):
        if not layer_name in self.layer_cache:
            return
        surf = self.layer_cache[layer_name]["surface"]
        offset = self.layer_cache[layer_name]["offset"]

        self.gameSurface.blit(surf,
            (offset[0] -self.camera[0] * speed,
            offset[1] -self.camera[1] * speed))

    def render_tiles(self, dt):
        # sort layers numerically so draw order is correct
        if self.currentMapIndex > 1:
            self.cloudManager.update(self.gameSurface, self.camera, self.player)


        for layer_name in self.sorted_layers:
            layer_index = int(layer_name.split("_")[1])
            speed = self.layer_speeds[layer_index]
            tiles_list = self.tiles[layer_name]

            # --- draw static cached layer ---
            #self.render_static_layer(layer_name, speed)

            # --- draw dynamic tiles ---
            for num, tile in enumerate(tiles_list):
                if not utils.tile_visible(tile, self.camera, speed, self.gameWidth, self.gameHeight):
                    continue
                
                self.handle_specific_tiles(layer_name, num, tile)
                self.handle_specific_tile_graphics(dt, tile, speed)

            # --- draw player exactly at layer 0 ---
            if layer_index == 0:
                if self.player.inventory["secondary slot"] != 0 and not self.player.wallStick:
                    self.ui_stack[3] = self.player.inventory["secondary slot"].renderEquipped(self.gameSurface, self.camera)
                if self.player.inventory["active slot"] != 0 and not self.player.wallStick:
                    self.ui_stack[4] = self.player.inventory["active slot"].renderEquipped(self.gameSurface, self.camera)
                self.ui_stack[1] = self.player.draw(self.gameSurface, self.camera, self.controller)

                self.rainEmitter.update(self.gameSurface, self.camera)
                self.sparkEmitter.update(self.gameSurface, self.camera)
                if self.sparkEmitter.state == "soul" or self.sparkEmitter.state == "spark":
                    for i, spark in sorted(enumerate(self.sparks), reverse=True):
                        if self.sparkEmitter.state == "soul":
                            spark.speedRate = 0.2
                            spark.soul = True
                            spark.velocity_adjust(1.2, 1, 7, 2) # soul setting
                            spark.move(0.5)
                        else:
                            spark.move(1) 

                        spark.draw(self.gameSurface, self.camera)

                        if not spark.alive:
                            self.sparks.pop(i)

                self.handle_items()

    def draw_ui(self):
        for sprite_item, sprites in self.ui_stack.items():
            for image, pos in sprites.values():            
                self.gameSurface.blit(image, pos)

    def draw_text(self, currentState):
        for stateName, state in self.text.items():
            if stateName == currentState:
                for textName, textData in state.items():
                    self.window.blit(textData[0], textData[1])

    def render_game(self, dt, last_stack):
        if self.currentMapIndex != 0:
            self.gameSurface.fill((23, 10, 7))
        self.render_tiles(dt)

        self.storm.update()
        self.storm.draw(self.gameSurface)

        if self.lightingEnabled:
            self.darkness.begin()
            self.darkness.apply(self.player_light)
            self.darkness.end(self.gameSurface)

        if last_stack != self.ui_stack:
            self.draw_ui()
        
        if self.currentMapIndex == 0:
            self.draw_tutorial_text(self.gameSurface)

        self.render_timer()
        
    def render_graphics(self, dt):
        self.window.fill((0,0,0))
        self.gameSurface.fill((0,0,0))
        last_stack = self.ui_stack.copy()
        realmx = pygame.mouse.get_pos()[0]
        realmy = pygame.mouse.get_pos()[1]

        if self.state == "GameState":
            if self.currentMapIndex == 0:
                self.gameSurface.fill((20,20,20))
            elif self.currentMapIndex == 1:
                self.gameSurface.fill((87, 130, 220))
            else:
                self.gameSurface.fill((0,0,0))

            self.render_game(dt, last_stack)

        elif self.state == "MainMenuState":
            self.window.blit(pygame.transform.scale(self.splashScreenBack, (1920, 1080)), (0, 0))

            self.screenEmitter.start_screen()
            self.screenEmitter.update(self.window, self.camera)
            
            for index, (buttonName, button) in enumerate(self.buttons["MainMenuState"].items()):
                if self.controller == None:
                    button.update(self.window, True, False, self.controller)
                else:
                    if index == int(self.selectionIndex):
                        button.selected = True
                    else:
                        button.selected = False
                    button.update(self.window, True, True, self.controller)
                    if self.controllerDelay > 0:
                        button.colliding = False

            if last_stack != self.ui_stack:
                self.draw_ui()

            self.littleDudeRotationAngle = utils.draw_mouse(realmx, realmy, self.window, self.controller, self.littleDudeRotationAngle, self.mouseImg)
            self.draw_text(self.state)
        
        elif self.state == "SettingState":
            for index, (buttonName, button) in enumerate(self.buttons["SettingState"].items()):
                if self.controller == None:
                    button.update(self.window, True, False, self.controller)
                else:
                    if index == int(self.selectionIndex):
                        button.selected = True
                    else:
                        button.selected = False
                    button.update(self.window, True, True, self.controller)
                    if self.controllerDelay > 0:
                        button.colliding = False

            if last_stack != self.ui_stack:
                self.draw_ui()

            self.littleDudeRotationAngle = utils.draw_mouse(realmx, realmy, self.window, self.controller, self.littleDudeRotationAngle, self.mouseImg)
            self.draw_text(self.state)
        
        elif self.state == "LeaderBoardState":
            for index, (buttonName, button) in enumerate(self.buttons["LeaderBoardState"].items()):
                if self.controller == None:
                    button.update(self.window, True, False, self.controller)
                else:
                    if index == int(self.selectionIndex):
                        button.selected = True
                    else:
                        button.selected = False
                    button.update(self.window, True, True, self.controller)
                    if self.controllerDelay > 0:
                        button.colliding = False

            if last_stack != self.ui_stack:
                self.draw_ui()

            self.leaderBoard.update()
            self.leaderBoard.draw(self.window)
            
            self.littleDudeRotationAngle = utils.draw_mouse(realmx, realmy, self.window, self.controller, self.littleDudeRotationAngle, self.mouseImg)
            self.draw_text(self.state)
        
        elif self.state == "InGameStateSettings":
            for index, (buttonName, button) in enumerate(self.buttons["InGameStateSettings"].items()):
                if self.controller == None:
                    button.update(self.window, True, False, self.controller)
                else:
                    if index == int(self.selectionIndex):
                        button.selected = True
                    else:
                        button.selected = False
                    button.update(self.window, True, True, self.controller)
                    if self.controllerDelay > 0:
                        button.colliding = False

            if last_stack != self.ui_stack:
                self.draw_ui()

            self.littleDudeRotationAngle = utils.draw_mouse(realmx, realmy, self.window, self.controller, self.littleDudeRotationAngle, self.mouseImg)
            self.draw_text(self.state)

        elif self.state == "WorldSelectionState":
            self.handle_map(self.window)
            for index, (buttonName, button) in enumerate(self.buttons["WorldSelectionState"].items()):
                if self.controller == None:
                    button.update(self.window, True, False, self.controller)
                else:
                    if index == int(self.selectionIndex):
                        button.selected = True
                    else:
                        button.selected = False
                    button.update(self.window, True, True, self.controller)
                    if self.controllerDelay > 0:
                        button.colliding = False

            if last_stack != self.ui_stack:
                self.draw_ui()

            self.littleDudeRotationAngle = utils.draw_mouse(realmx, realmy, self.window, self.controller, self.littleDudeRotationAngle, self.mouseImg)
            self.draw_text(self.state)

        elif self.state == "TheEndState":
            self.handle_map(self.window)
            for index, (buttonName, button) in enumerate(self.buttons["TheEndState"].items()):
                if self.controller == None:
                    button.update(self.window, True, False, self.controller)
                else:
                    if index == int(self.selectionIndex):
                        button.selected = True
                    else:
                        button.selected = False
                    button.update(self.window, True, True, self.controller)
                    if self.controllerDelay > 0:
                        button.colliding = False

            if last_stack != self.ui_stack:
                self.draw_ui()

            self.littleDudeRotationAngle = utils.draw_mouse(realmx, realmy, self.window, self.controller, self.littleDudeRotationAngle, self.mouseImg)
            self.draw_text(self.state)

    def update_controller_selection(self):
        axis = self.controller.get_axis(1)
        deadzone = 0.3
        if axis > deadzone and self.axisReady and self.selectionIndex < self.maxButtons - 1:
            self.selectionIndex += 1
            self.axisReady = False
        elif axis < -deadzone and self.selectionIndex > 0 and self.axisReady:
            self.selectionIndex -= 1
            self.axisReady = False
        elif -deadzone < axis < deadzone:
            self.axisReady = True

    def update_game(self, dt, keys, mx, my):
        self.cloudManager.range = [self.player.rect.bottom, self.player.rect.bottom + 700]
        if self.updateRain:
            if self.rainLength > 0:
                self.rainLength -= 1
                self.rainTimer += 1
                self.rainEmitter.rainStartPos = [[int(self.camera[0]), int(self.camera[1])], [self.gameSurface.get_width()+int(self.camera[0]), int(self.camera[1])]]
                self.rainEmitter.rainEndPos = self.gameSurface.get_height() + self.camera[1]
                self.rainEmitter.make_rain()
            else:
                self.rainTimer = 0
        else:
            self.rainTimer = 0

        if len(self.rainEmitter.particles) == 0 and not self.storm.currentAnimation == "comeOut" and self.rainTimer == 0:
            self.storm.comeOut()

        self.player.update(dt, keys, self.tiles, self.controller, (mx, my), self.camera)
        if self.player.spawn:
            self.player.spawn = False
            self.currentMapIndex = int(self.player.spawnLevel[-1])
            self.load_level(True)

        self.camera[0] += ((self.player.x - self.gameWidth // 2) - self.camera[0]) * 0.1
        self.camera[1] += ((self.player.y - self.gameHeight + 256) - self.camera[1]) * 0.5

        if self.lightingEnabled:
            self.player_light.pos[0] = self.player.x + (self.player.width/2) - self.camera[0]
            self.player_light.pos[1] = self.player.y + (self.player.height/2) - self.camera[1]
        
        for item in self.items:
            if item.name == "Barrel":
                item.update(self.rainTimer)
            else:
                item.update()

        if self.player.inventory["secondary slot"] != 0:
            self.player.inventory["secondary slot"].update(self.rainTimer)

        self.render_graphics(dt)

        scaled = pygame.transform.scale(
            self.gameSurface,
            (self.screenWidth, self.screenHeight)
        )
        self.window.blit(scaled, (0, 0))
        pygame.display.flip()

    def update(self):
        while self.running:
            self.restart = False
            dt = self.clock.tick(60) / 1000
            keys = pygame.key.get_pressed()
            mx, my = self.get_game_mouse_pos()

            if self.controller != None:
                self.update_controller_selection()
                if self.controllerDelay > 0:
                    self.controllerDelay -= 1
                if self.controller.get_button(7):
                    self.state = "InGameStateSettings"
                    self.selectionIndex = 0

            self.rainChance = random.randrange(0, 5000)
            if self.rainChance == 50:
                if self.rainLength == 0:
                    self.storm.comeIn()
                self.rainLength += 300

            if self.pickup_delay > 0: self.pickup_delay -= 1

            if self.player.deathTimer >= 200:
                self.respawn()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "InGameStateSettings"

                    if event.key == pygame.K_RCTRL:
                        self.player.health = 0

                    if event.key == pygame.K_r:
                        self.restart = True
                        self.running = False
                
                    if event.key == pygame.K_t:
                        if self.tutorialEnabled:
                            self.tutorialEnabled = False
                            self.player.spawnOrientation = [False, False, False, True]
                            self.player.spawnKey = 0
                            self.player.spawnLevel = "level1"
                            self.player.spawn = True
                    
                if self.controller is None:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        self.clicking = True
                    if event.type == pygame.MOUSEBUTTONUP:
                        self.clicking = False
                
            if self.state == "LeaderBoardState":
                self.leaderBoard.handle_event(event)
                self.maxButtons = len(self.buttons["LeaderBoardState"])
                for buttonName, button in self.buttons["LeaderBoardState"].items():
                    if buttonName == "backButton" and button.colliding:
                        self.state = "MainMenuState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0

                self.render_graphics(dt)
                pygame.display.flip()    

            if self.state == "GameState":
                self.update_game(dt, keys, mx, my)
                if self.timerRunning:
                    self.timer += dt
            
            elif self.state == "MainMenuState":
                self.maxButtons = len(self.buttons["MainMenuState"])
                for buttonName, button in self.buttons["MainMenuState"].items():
                    if buttonName == "playButton" and button.colliding:
                        self.state = "WorldSelectionState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0
                    if buttonName == "settingsButton" and button.colliding:
                        self.state = "SettingState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0
                    if buttonName == "leaderBoardButton" and button.colliding:
                        self.state = "LeaderBoardState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0
                    if buttonName == "quitButton" and button.colliding:
                        self.running = False

                self.render_graphics(dt)
                pygame.display.flip()
            
            elif self.state == "SettingState":
                self.maxButtons = len(self.buttons["SettingState"])
                for buttonName, button in self.buttons["SettingState"].items():
                    if buttonName == "backButton" and button.colliding:
                        self.state = "MainMenuState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0
                    if buttonName == "lighting" and button.colliding:
                        self.lightingEnabled = not self.lightingEnabled
                
                self.render_graphics(dt)
                pygame.display.flip()
                
            elif self.state == "InGameStateSettings":
                self.maxButtons = len(self.buttons["InGameStateSettings"])
                for index, (buttonName, button) in enumerate(self.buttons["InGameStateSettings"].items()):
                    if self.controller == None:
                        button.update(self.window, True, False, self.controller)
                    else:
                        if index == int(self.selectionIndex):
                            button.selected = True
                        else:
                            button.selected = False
                        button.update(self.window, True, True, self.controller)
                    if buttonName == "continueButton" and button.colliding:
                        self.state = "GameState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0
                    if buttonName == "exitButton" and button.colliding:
                        self.state = "MainMenuState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0

                self.render_graphics(dt)
                pygame.display.flip()

            elif self.state == "WorldSelectionState":
                self.maxButtons = len(self.buttons["WorldSelectionState"])
                for buttonName, button in self.buttons["WorldSelectionState"].items():
                    if button.colliding:
                        self.load_level(False)
                        self.state = "GameState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0

                self.render_graphics(dt)
                pygame.display.flip()

            elif self.state == "TheEndState":
                self.maxButtons = len(self.buttons["TheEndState"])
                for buttonName, button in self.buttons["TheEndState"].items():
                    if buttonName == "mainMenu" and button.colliding:
                        self.state = "MainMenuState"
                        self.controllerDelay = 30
                        self.selectionIndex = 0
                
                self.render_graphics(dt)
                pygame.display.flip()

if __name__ == "__main__":
    restart = True

    while restart:
        game = Game()
        game.update()
        restart = game.restart