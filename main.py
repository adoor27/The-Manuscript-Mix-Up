"""The Manuscript Mix-Up: entry point and game loop. Run with: python main.py"""
import json
import sys

import pygame

import settings as S
from scenes.library import CollectRoom, ShelvingRoom
from scenes.story import StoryScene
from scenes.title import TitleScreen
from ui.text import load_font


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((S.WIDTH, S.HEIGHT), pygame.SCALED)
        pygame.display.set_caption(S.TITLE)
        self.clock = pygame.time.Clock()
        self.fonts = {
            "title": load_font(34, bold=True),
            "body": load_font(22),
            "small": load_font(18),
        }
        self.story = json.loads((S.DATA_DIR / "story.json").read_text(encoding="utf-8"))
        self.running = True
        self.scene = None
        self.rooms = []
        self.books = []          # every book in the game; each knows if it is in a room,
        self.won = False         # your inventory, or on a shelf
        self.current_room = 0
        self.change_scene(TitleScreen(self))

    def change_scene(self, scene):
        """Swap the active scene (title screen, rooms, ending)."""
        self.scene = scene

    def show_intro(self):
        """After Start: the letter on parchment, then the first room."""
        self.change_scene(StoryScene(self, self.story["intro"], [("Begin", self.start_game)]))

    def finish(self):
        """Every book is shelved correctly: show the ending."""
        self.won = True
        self.change_scene(StoryScene(self, self.story["ending"],
                                     [("Back to Title", self.to_title), ("Quit", self.quit)]))

    def to_title(self):
        self.change_scene(TitleScreen(self))

    def quit(self):
        self.running = False

    def start_game(self):
        """Build every room fresh (this also creates the books) and enter the first one."""
        self.rooms, self.books, self.won = [], [], False
        for index, name in enumerate(S.ROOM_FILES):
            data = json.loads((S.DATA_DIR / name).read_text(encoding="utf-8"))
            room_class = ShelvingRoom if data["type"] == "shelving" else CollectRoom
            self.rooms.append(room_class(self, data, index))
        self.go_to_room(0)

    def go_to_room(self, index):
        """Rooms stay alive between visits, so the game remembers what you did in each."""
        self.current_room = index
        self.change_scene(self.rooms[index])

    def run(self):
        while self.running:
            dt = self.clock.tick(S.FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                      and not getattr(self.scene, "menu_open", False)):
                    self.running = False  # Esc quits, unless it is closing the Move menu
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_TAB:
                    pygame.display.toggle_fullscreen()  # Tab: fullscreen on/off
                else:
                    self.scene.handle_event(event)
            self.scene.update(dt)
            self.scene.draw(self.screen)
            pygame.display.flip()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
