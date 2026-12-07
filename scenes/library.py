"""A library room: pick a book from the cart, read the clue within an put it back in the right place!"""

from __future__ import annotations

import json
from dataclasses import dataclass, field 
from pathlib import Path

import pygame
import settings as S
from scenes.base import Scene
from ui.text import draw_wrapped

GAP = 20
SHELF_Y, SLOT_H = 95, 190
CLUE_RECT = pygame.Rect(60, 335, S.WIDTH - 120, 120)
CART_Y, BOOK_W, BOOK_H = 520, 140, 140


@dataclass
class Book:
    id: str
    title: str
    color: tuple
    correct_slot: str
    clue: str
    placed_in: str | None = None
    rect: pygame.Rect = field(default_factory=lambda: pygame.Rect(0, 0, 0, 0))

@dataclass
class Slot:
    id: str
    label: str
    rect: pygame.Rect
    book: Book | None = None


class LibraryScene(Scene):
    def __init__(self, game, data_path):
        super().__init__(game)
        self.data_path = Path(data_path)
        self.load()

    #setup
    def load(self):
        data = json.loads(self.data_path.read_text(encoding="utf-8"))
        self.room_name = data["room_name"]
        self.intro = data["intro"]

        n = len(data["slots"])
        slot_w = min(160, (S.WIDTH - 120 - (n - 1) * GAP) // n)
        start_x = (S.WIDTH - (n * slot_w + (n - 1) * GAP)) // 2
        self.slots = [
             Slot(s["id"], s["label"],
                    pygame.Rect(start_x + i * (slot_w + GAP), SHELF_Y, slot_w, SLOT_H))
            for i, s in enumerate(data["slots"])
        ]
        self.books = [
            Book(b["id"], b["title"], tuple(b["color"]), b["slot"], b["clue"])
            for b in data["books"]
        ]
        
        self.selected: Book | None = None
        self.message, self.message_color, self.message_timer = "", S.PAPER, 0.0
        self.won = False
        self.layout_cart()

    def layout_cart(self):
        """Position unplaced books along the cart, placed books inside slots."""
        cart = [b for b in self.books if b.placed_in is None]
        total = len(cart) * BOOK_W + max(len(cart) - 1, 0) * GAP
        x = (S.WIDTH - total) // 2
        for book in cart:
            book.rect = pygame.Rect(x, CART_Y, BOOK_W, BOOK_H)
            x += BOOK_W + GAP
        for slot in self.slots:
            if slot.book:
                slot.book.rect = slot.rect.inflate(-24, -24)

    #logic
    def say(self, text, color=S.PAPER, seconds=3.0):
        self.message, self.message_color, self.message_timer = text, color, seconds

    def try_place(self, book, slot):
        if book.correct_slot == slot.id:
            slot.book, book.placed_in = book, slot.id
            self.selected = None
            self.layout_cart()
            if all(b.placed_in for b in self.books):
                self.won = True
            else:
                self.say("The book slides neatly into place.", S.GOOD)
        else:
            self.say("It doesn't feel right. Check the clue again.", S.BAD)

    #events/update
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.load()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.won:
            pos = event.pos
            for book in self.books:
                if book.placed_in is None and book.rect.collidepoint(pos):
                    self.selected = None if self.selected is book else book
                    return
            for slot in self.slots:
                if slot.rect.collidepoint(pos) and self.selected and slot.book is None:
                    self.try_place(self.selected, slot)
                    return
            self.selected = None  # clicked empty space

    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""

    #drawing
    def draw_book(self, surface, book, selected=False):
        rect = book.rect.move(0, -12) if selected else book.rect
        pygame.draw.rect(surface, book.color, rect, border_radius=6)
        pygame.draw.rect(surface, S.ACCENT if selected else S.INK, rect, 3, border_radius=6)
        draw_wrapped(surface, book.title, self.game.fonts["small"], S.PAPER,
                     rect.inflate(-20, -20), align="center")

    def draw(self, surface):
        fonts, mouse = self.game.fonts, pygame.mouse.get_pos()
        surface.fill(S.BG)

        surface.blit(fonts["title"].render(self.room_name, True, S.ACCENT), (60, 20))
        draw_wrapped(surface, self.intro, fonts["small"], S.PAPER,
                     pygame.Rect(60, 62, S.WIDTH - 120, 24))

        # shelf slots
        for slot in self.slots:
            hover = self.selected and not slot.book and slot.rect.collidepoint(mouse)
            pygame.draw.rect(surface, S.SHELF_DARK, slot.rect, border_radius=6)
            pygame.draw.rect(surface, S.ACCENT if hover else S.SHELF, slot.rect, 4, border_radius=6)
            if slot.book:
                self.draw_book(surface, slot.book)
            label = fonts["small"].render(slot.label, True, S.ACCENT)
            surface.blit(label, (slot.rect.centerx - label.get_width() // 2, slot.rect.bottom + 8))

        # clue card
        pygame.draw.rect(surface, S.PAPER, CLUE_RECT, border_radius=4)
        inner = CLUE_RECT.inflate(-30, -24)
        if self.selected:
            surface.blit(fonts["body"].render(self.selected.title, True, S.INK), inner.topleft)
            draw_wrapped(surface, f"\u201c{self.selected.clue}\u201d", fonts["body"], S.INK,
                         pygame.Rect(inner.x, inner.y + 32, inner.w, inner.h - 32))
        else:
            draw_wrapped(surface, "Select a book from your cart to read its clue card.",
                         fonts["body"], S.INK, inner)

        # feedback message
        if self.message:
            msg = fonts["body"].render(self.message, True, self.message_color)
            surface.blit(msg, (S.WIDTH // 2 - msg.get_width() // 2, 468))

        # cart
        surface.blit(fonts["small"].render("Your cart", True, S.PAPER), (60, CART_Y - 28))
        for book in self.books:
            if book.placed_in is None:
                self.draw_book(surface, book, selected=book is self.selected)

        if self.won:
            overlay = pygame.Surface((S.WIDTH, S.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            surface.blit(overlay, (0, 0))
            for text, font, color, y in [
                ("Every book is home.", fonts["title"], S.ACCENT, 290),
                ("Press R to play again or ESC to quit.", fonts["body"], S.PAPER, 350),
            ]:
                img = font.render(text, True, color)
                surface.blit(img, (S.WIDTH // 2 - img.get_width() // 2, y))