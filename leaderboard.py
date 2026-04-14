import pygame, requests, random

class Leaderboard:
    def __init__(self, url, player_name, controller=None):
        self.base_url = url
        self.player_name = player_name
        self.url = url + "leaderboard/"

        self.font = pygame.font.SysFont("arial", 26)
        self.small_font = pygame.font.SysFont("arial", 20)

        self.times = []
        self.player_rank = None

        self.verified = False

        # scrolling
        self.scroll_offset = 0
        self.target_scroll = 0

        self.controller = controller

        # layout
        self.visible_height = 300
        self.row_height = 30

    def toggle_verified(self):
        self.verified = not self.verified
        print("Verified:", self.verified)

        # 🔹 Update YOUR entry in Firebase immediately
        player_url = self.url + f"{self.player_name}.json"

        try:
            existing = requests.get(player_url).json()

            if existing:
                existing["verified"] = self.verified
                requests.put(player_url, json=existing)
                print("Database updated with verified =", self.verified)
            else:
                print("No run found to verify.")

        except Exception as e:
            print("Error updating verification:", e)

    def insert_time(self, username, time):
        player_url = self.url + f"{username}.json"
        existing = requests.get(player_url).json()

        if (not existing) or (time < existing.get("time", float("inf"))):
            data = {
                "username": username,
                "time": time,
                "verified": self.verified
            }
            requests.put(player_url, json=data)

    def get_times(self):
        try:
            response = requests.get(self.url + ".json")
            data = response.json()

            if not data:
                self.times = []
                return

            self.times = sorted(list(data.values()), key=lambda x: x["time"])

            self.player_rank = None
            for i, entry in enumerate(self.times):
                if entry["username"] == self.player_name:
                    self.player_rank = i
                    break

            if self.player_rank is not None:
                self.target_scroll = self.player_rank * self.row_height

        except Exception as e:
            print("Error:", e)

    def clamp_scroll(self):
        max_scroll = max(0, len(self.times) * self.row_height - self.visible_height)
        self.target_scroll = max(0, min(self.target_scroll, max_scroll))

    def update(self):
        self.clamp_scroll()

        # smoother & tighter
        self.scroll_offset += (self.target_scroll - self.scroll_offset) * 0.15

        # 🎮 Controller input
        if self.controller:
            hat = self.controller.get_hat(0)
            if hat[1] == 1:   # up
                self.target_scroll -= 10
            elif hat[1] == -1:  # down
                self.target_scroll += 10

    def draw_scrollbar(self, screen, x, y):
        total_height = len(self.times) * self.row_height

        if total_height <= self.visible_height:
            return  # no need for scrollbar

        bar_height = (self.visible_height / total_height) * self.visible_height
        scroll_ratio = self.scroll_offset / total_height
        bar_y = y + scroll_ratio * self.visible_height

        pygame.draw.rect(screen, (60, 60, 60), (x, y, 8, self.visible_height))
        pygame.draw.rect(screen, (180, 180, 180), (x, bar_y, 8, bar_height))

    def draw(self, screen):
        y_start = 80

        title = self.font.render("LEADERBOARD", True, (255, 255, 255))
        screen.blit(title, (screen.get_width()/2 - title.get_width()/2, 30))

        clip_rect = pygame.Rect(0, y_start, screen.get_width(), self.visible_height)
        screen.set_clip(clip_rect)

        for i, entry in enumerate(self.times):
            y = y_start + i * self.row_height - self.scroll_offset

            if y < y_start - self.row_height or y > y_start + self.visible_height:
                continue

            is_player = (entry["username"] == self.player_name)

            color = (200, 200, 200)
            if is_player:
                color = (255, 215, 0)

            verified_tag = " VERIFIED" if entry.get("verified") else ""

            text = f"{i+1}. {entry['username']} - {entry['time']:.2f}s{verified_tag}"
            render = self.small_font.render(text, True, color)

            screen.blit(render, (screen.get_width()/2 - render.get_width()/2, y))

        screen.set_clip(None)

        # scrollbar
        self.draw_scrollbar(screen, 555, y_start)

        # player rank
        if self.player_rank is not None:
            text = f"YOU: Rank #{self.player_rank + 1}"
            render = self.font.render(text, True, (255, 255, 255))
            screen.blit(render, (screen.get_width()/2 - render.get_width()/2, screen.get_height() - render.get_height() - 10))

        # controls hint
        hint = "D-PAD to scroll" if self.controller else "ARROW KEYS to scroll"
        hint_render = self.small_font.render(hint, True, (180, 180, 180))
        screen.blit(hint_render, (350, 30))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_v:
                self.toggle_verified()

            if not self.controller:
                if event.key == pygame.K_DOWN:
                    self.target_scroll += 60
                if event.key == pygame.K_UP:
                    self.target_scroll -= 60