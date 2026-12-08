"""A story screen: text types itself out on parchment. Used for the intro and the ending."""
import pygame

import settings as S
from scenes.base import Scene
from ui.button import Button
from ui.text import load_font, wrap_text

INK = (62, 44, 30)           # dark brown ink
TEXT_X, TEXT_W = 130, 740    # where the text sits on the parchment
TEXT_TOP, TEXT_BOTTOM = 130, 590
SPEED = 45                   # characters revealed per second


class StoryScene(Scene):
    def __init__(self, game, data, buttons):
        """data: {"heading", "paragraphs", "italic"}; buttons: [(label, function), ...]"""
        super().__init__(game)
        self.heading = data["heading"]
        self.background = self.load_background()
        # use the biggest font size whose wrapped text still fits on the page
        for size in (26, 24, 22, 20, 18):
            self.font = load_font(size, italic=data.get("italic", False))
            self.line_h = self.font.get_linesize() + 6
            self.lines = []
            for paragraph in data["paragraphs"]:
                self.lines += wrap_text(paragraph, self.font, TEXT_W) + [""]
            self.lines.pop()                       # no blank line after the last paragraph
            if len(self.lines) * self.line_h <= TEXT_BOTTOM - TEXT_TOP:
                break
        self.total = sum(len(line) for line in self.lines)
        self.shown = 0.0
        gap, width = 20, 200
        x = (S.WIDTH - (len(buttons) * width + (len(buttons) - 1) * gap)) // 2 + width // 2
        self.buttons = []
        for label, action in buttons:
            self.buttons.append(Button(label, (x, 628), game.fonts["small"], size=(width, 44),
                                       on_click=action))
            x += width + gap

    @property
    def done(self):
        return self.shown >= self.total

    def load_background(self):
        path = S.ASSETS_DIR / "backgrounds" / "parchment.png"
        if not path.exists():
            return None
        image = pygame.image.load(str(path)).convert()
        if image.get_size() != (S.WIDTH, S.HEIGHT):
            image = pygame.transform.smoothscale(image, (S.WIDTH, S.HEIGHT))
        return image

    def handle_event(self, event):
        click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        key = event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN)
        if not self.done:
            if click or key:
                self.shown = self.total        # skip to the full text
        elif click:
            for button in self.buttons:
                if button.handle_event(event):
                    return
        elif key and self.buttons:
            self.buttons[0].on_click()         # Space / Enter = the first button

    def update(self, dt):
        if not self.done:
            self.shown = min(self.total, self.shown + SPEED * dt)

    def draw(self, surface):
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill((222, 204, 160))
        heading = self.game.fonts["title"].render(self.heading, True, INK)
        surface.blit(heading, heading.get_rect(center=(S.WIDTH // 2, 85)))

        remaining, y = int(self.shown), TEXT_TOP
        for line in self.lines:
            if remaining <= 0:
                break
            if line:
                surface.blit(self.font.render(line[:remaining], True, INK), (TEXT_X, y))
            remaining -= len(line)
            y += self.line_h

        if self.done:
            for button in self.buttons:
                button.draw(surface)
        else:
            hint = self.game.fonts["small"].render("Click or press Space to skip", True, INK)
            surface.blit(hint, hint.get_rect(center=(S.WIDTH // 2, 635)))
