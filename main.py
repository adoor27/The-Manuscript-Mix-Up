"""The Manuscript Mix-Up: entry point and game loop. Run with: python main.py"""

import sys 
import pygame

import settings as S
from scenes.library import LibraryScene
from ui.text import load_font


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((S.WIDTH, S.HEIGHT))
        pygame.display.set_caption(S.TITLE)
        self.clock = pygame.time.Clock()
        self.fonts = {
            "title": load_font(34, bold=True),
            "body": load_font(22),
            "small": load_font(18), 
        }
        self.running = True
        self.scene = None
        self.change_scene(LibraryScene(self, S.DATA_DIR / "room1.json"))

    def change_scene(self, scene):
        """Swap the active scene."""
        self.scene = scene

    def run(self):
        while self.running:
            dt = self.clock.tick(S.FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                else:
                    self.scene.handle_event(event)
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
