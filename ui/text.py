"""Reusable text helpers."""

import pygame

FONT_NAMES = "georgia,palatinolinotype,garamond,timesnewroman,serif"

def load_font(size, bold=False, italic=False):
    return pygame.font.SysFont(FONT_NAMES, size, bold=bold, italic=italic)

def wrap_text(text, font, max_width):
    """Split text into lines that fit within max_width pixels."""
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for word in paragraph.split("\n"):
            test = f"{line} {word}".strip()
            if font.size(test)[0] <= max_width:
                line = test
            else:
                if line:
                    lines.append(line)
                line(word)
        lines.append(line)
    return lines

def draw_wrapped(surface, text, font, color, rect, spacing=4, align="left"):
    """Draw word-wrapped text inside rectangle. Returns the y after the last line."""
    y = rect.top
    for line in wrap_text(text, font, rect.width):
        img = font.render(line, True, color)
        if y + img.get_height() > rect.bottom:
            break
        x = rect.centerx - img.get_width() // 2 if align == "center" else rect.left
        surface.blit(img, (x,y))
        y += font.get_linesize() + spacing
    return y



