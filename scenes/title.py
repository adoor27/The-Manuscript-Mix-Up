"""Title screen: game name, Start and Quit buttons"""

import math
import random
import pygame
import settings as S

from scenes.base import Scene
from scenes.library import LibraryScene
from ui.button import Button
from ui.text import load_font

SPINE_COLORS = [(110, 44, 56), (38, 82, 104), (64, 92, 60), (96, 76, 40), (84, 58, 98)]
SHELF_Y = 640


class TitleScreen(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0.0
        self.big = load_font(64, bold=True)
        self.sub = load_font(22, italic=True)
        self.buttons = [
            Button("Start", (S.WIDTH // 2, 380), game.fonts["body"], on_click=self.start),
            Button("Quit", (S.WIDTH // 2, 448), game.fonts["body"], on_click=self.quit),
        ]
        self.spines = self.make_spines()
 
    def make_spines(self):
        """Row of book spines (random but the same every run) standing on a shelf."""
        rng = random.Random(7)
        spines, x = [], 60
        while x < S.WIDTH - 60:
            w, h = rng.randint(22, 44), rng.randint(60, 110)
            w = min(w, S.WIDTH - 60 - x)
            spines.append((pygame.Rect(x, SHELF_Y - h, w, h), rng.choice(SPINE_COLORS)))
            x += w + 3
        return spines
 
    def start(self):
        self.game.change_scene(LibraryScene(self.game, S.DATA_DIR / "room1.json"))
 
    def quit(self):
        self.game.running = False
 
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.start()
            return
        for button in self.buttons:
            if button.handle_event(event):
                return
 
    def update(self, dt):
        self.t += dt
 
    def draw(self, surface):
        surface.fill(S.BG)
 
        # flickering lamp glow behind the title
        glow = pygame.Surface((S.WIDTH, S.HEIGHT), pygame.SRCALPHA)
        flicker = 30 + 8 * math.sin(self.t * 3) + 4 * math.sin(self.t * 7.3)
        pygame.draw.circle(glow, (*S.ACCENT, int(flicker)), (S.WIDTH // 2, 200), 260)
        surface.blit(glow, (0, 0))
 
        title = self.big.render(S.TITLE, True, S.ACCENT)
        surface.blit(title, title.get_rect(center=(S.WIDTH // 2, 170)))
        tagline = self.sub.render("Every book has a place. Someone knew where.", True, S.PAPER)
        surface.blit(tagline, tagline.get_rect(center=(S.WIDTH // 2, 235)))
 
        for button in self.buttons:
            button.draw(surface)
 
        hint = self.game.fonts["small"].render("or press Enter to begin", True, S.PAPER)
        surface.blit(hint, hint.get_rect(center=(S.WIDTH // 2, 505)))
 
        # decorative shelf
        for rect, color in self.spines:
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, S.INK, rect, 2)
        pygame.draw.rect(surface, S.SHELF, (40, SHELF_Y, S.WIDTH - 80, 14))