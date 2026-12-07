"""A clickable event text button"""

import pygame

import settings as S

class Button:
    def __init__(self, text, center, font, size=(240, 52), on_click=None):
        self.text = text
        self.font = font
        self.on_click = on_click
        self.rect = pygame.Rect(0, 0, *size)
        self.rect.center = center

    def handle_event(self, event):
        """Call on_click if the button was left-clicked. Returns True if so."""

        if(event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
           and self.rect.collidepoint(event.pos)):
            if self.on_click:
                self.on_click()
            return True
        return False

    def draw(self, surface):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(surface, S.SHELF if hover else S.PANEL, self.rect, border_radius=6)
        pygame.draw.rect(surface, S.ACCENT if hover else S.SHELF, self.rect, 3, border_radius=6)
        img = self.font.render(self.text, True, S.ACCENT if hover else S.PAPER)
        surface.blit(img, img.get_rect(center=self.rect.center))