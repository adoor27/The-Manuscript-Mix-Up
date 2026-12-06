"""Reusable text helpers."""

import pygame

FONT_NAMES = "georgia,palatinolinotype,garamond,timesnewroman,serif"

def load_font(size, bold=False, italic=False):
    return pygame.font.SysFont(FONT_NAMES, size, bold=bold, italic=italic)