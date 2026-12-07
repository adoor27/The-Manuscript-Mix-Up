"""Rooms: ShelvingRoom (the Reading Room) and CollectRoom (rooms where books are found)."""
from __future__ import annotations

from dataclasses import dataclass, field

import pygame

import settings as S
from scenes.base import Scene
from ui.button import Button
from ui.text import draw_wrapped

GAP = 20
SHELF_Y, SLOT_H = 95, 190
CLUE_RECT = pygame.Rect(60, 335, S.WIDTH - 120, 120)
INV_Y, INV_W, INV_H = 520, 140, 140          # inventory bar
ROOM_BOOK_W, ROOM_BOOK_H = 110, 130          # books lying around in a room


@dataclass
class Book:
    id: str
    title: str
    color: tuple
    correct_slot: str
    clue: str
    found_in: int                             # index of the room it starts in
    state: str = "room"                       # "room" -> "inventory" -> "shelf"
    placed_in: str | None = None
    rect: pygame.Rect = field(default_factory=lambda: pygame.Rect(0, 0, 0, 0))


@dataclass
class Slot:
    id: str
    label: str
    rect: pygame.Rect
    book: Book | None = None


class RoomScene(Scene):
    """Shared by every room: header, inventory bar, room navigation, messages, win screen."""

    def __init__(self, game, data, index):
        super().__init__(game)
        self.index = index
        self.room_name = data["room_name"]
        self.intro = data["intro"]
        self.selected: Book | None = None
        self.message, self.message_color, self.message_timer = "", S.PAPER, 0.0
        self._nav = None

    # ---------- helpers ----------
    def say(self, text, color=S.PAPER, seconds=3.0):
        self.message, self.message_color, self.message_timer = text, color, seconds

    def inventory(self):
        return [b for b in self.game.books if b.state == "inventory"]

    def layout_inventory(self):
        inv = self.inventory()
        x = (S.WIDTH - (len(inv) * INV_W + max(len(inv) - 1, 0) * GAP)) // 2
        for book in inv:
            book.rect = pygame.Rect(x, INV_Y, INV_W, INV_H)
            x += INV_W + GAP
        return inv

    def nav_buttons(self):
        """One button per other room, right-aligned along the top (built on first use)."""
        if self._nav is None:
            self._nav, x = [], S.WIDTH - 60
            for room in reversed([r for r in self.game.rooms if r is not self]):
                x -= 220
                self._nav.append(Button(room.room_name, (x + 110, 36), self.game.fonts["small"],
                                        size=(220, 40),
                                        on_click=lambda i=room.index: self.game.go_to_room(i)))
                x -= 10
        return self._nav

    # ---------- events / update ----------
    def handle_event(self, event):
        """Handle input shared by all rooms. Returns True if the event was used."""
        if self.game.won:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.game.start_game()  # play again
            return True
        rooms = self.game.rooms
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.game.go_to_room((self.index + 1) % len(rooms))
                return True
            if pygame.K_1 <= event.key <= pygame.K_9 and event.key - pygame.K_1 < len(rooms):
                self.game.go_to_room(event.key - pygame.K_1)
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.nav_buttons():
                if button.handle_event(event):
                    return True
        return False

    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""

    # ---------- drawing ----------
    def draw_book(self, surface, book, rect, highlight=False):
        pygame.draw.rect(surface, book.color, rect, border_radius=6)
        pygame.draw.rect(surface, S.ACCENT if highlight else S.INK, rect, 3, border_radius=6)
        draw_wrapped(surface, book.title, self.game.fonts["small"], S.PAPER,
                     rect.inflate(-20, -20), align="center")

    def draw_inventory(self, surface):
        small = self.game.fonts["small"]
        surface.blit(small.render("Inventory", True, S.PAPER), (60, INV_Y - 28))
        inv = self.layout_inventory()
        if not inv:
            surface.blit(small.render("Empty", True, S.PAPER), (60, INV_Y + 8))
        for book in inv:
            raised = book is self.selected
            self.draw_book(surface, book, book.rect.move(0, -12) if raised else book.rect, raised)

    def draw_body(self, surface):
        """The middle of the screen. Each room type draws its own."""

    def draw(self, surface):
        fonts = self.game.fonts
        surface.fill(S.BG)
        surface.blit(fonts["title"].render(self.room_name, True, S.ACCENT), (60, 20))
        draw_wrapped(surface, self.intro, fonts["small"], S.PAPER,
                     pygame.Rect(60, 62, S.WIDTH - 120, 24))
        self.draw_body(surface)

        if self.message:
            msg = fonts["body"].render(self.message, True, self.message_color)
            surface.blit(msg, (S.WIDTH // 2 - msg.get_width() // 2, 462))
        self.draw_inventory(surface)
        for button in self.nav_buttons():
            button.draw(surface)

        if self.game.won:
            overlay = pygame.Surface((S.WIDTH, S.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            surface.blit(overlay, (0, 0))
            for text, font, color, y in [
                ("Every book is home.", fonts["title"], S.ACCENT, 290),
                ("Press R to play again or ESC to quit.", fonts["body"], S.PAPER, 350),
            ]:
                img = font.render(text, True, color)
                surface.blit(img, (S.WIDTH // 2 - img.get_width() // 2, y))


class ShelvingRoom(RoomScene):
    """The Reading Room: select a book from your inventory, shelve it, press Check."""

    def __init__(self, game, data, index):
        super().__init__(game, data, index)
        n = len(data["slots"])
        slot_w = min(200, (S.WIDTH - 120 - (n - 1) * GAP) // n)
        start_x = (S.WIDTH - (n * slot_w + (n - 1) * GAP)) // 2
        self.slots = [
            Slot(s["id"], s["label"],
                 pygame.Rect(start_x + i * (slot_w + GAP), SHELF_Y, slot_w, SLOT_H))
            for i, s in enumerate(data["slots"])
        ]
        self.check_button = Button("Check", (S.WIDTH - 150, 492), game.fonts["small"],
                                   size=(180, 40), on_click=self.check)

    # ---------- logic ----------
    def return_to_inventory(self, book):
        for slot in self.slots:
            if slot.book is book:
                slot.book = None
        book.state, book.placed_in = "inventory", None

    def place(self, book, slot):
        """Shelve a book with no judging. A book already in that slot goes back to inventory."""
        if slot.book is not None:
            self.return_to_inventory(slot.book)
        slot.book, book.state, book.placed_in = book, "shelf", slot.id
        self.selected = None

    def pick_up(self, book):
        self.return_to_inventory(book)
        self.selected = book

    def check(self):
        """Judge the whole shelf at once."""
        books = self.game.books
        if any(b.state == "room" for b in books):
            self.say("Some books are still missing. Search the other rooms.")
        elif any(b.state == "inventory" for b in books):
            self.say("Shelve every book before checking.")
        else:
            correct = sum(b.placed_in == b.correct_slot for b in books)
            if correct == len(books):
                self.game.won = True
            else:
                self.say(f"{correct} of {len(books)} books are in the right place. "
                         "Keep trying.", S.ACCENT, 4.0)

    # ---------- events ----------
    def handle_event(self, event):
        if super().handle_event(event):
            return True
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False
        if self.check_button.handle_event(event):
            return True
        for book in self.layout_inventory():
            if book.rect.collidepoint(event.pos):
                self.selected = None if self.selected is book else book
                return True
        for slot in self.slots:
            if slot.rect.collidepoint(event.pos):
                if self.selected:
                    self.place(self.selected, slot)
                elif slot.book:
                    self.pick_up(slot.book)
                return True
        self.selected = None  # clicked empty space
        return True

    # ---------- drawing ----------
    def draw_body(self, surface):
        fonts, mouse = self.game.fonts, pygame.mouse.get_pos()
        for slot in self.slots:
            hover = self.selected and slot.rect.collidepoint(mouse)
            pygame.draw.rect(surface, S.SHELF_DARK, slot.rect, border_radius=6)
            pygame.draw.rect(surface, S.ACCENT if hover else S.SHELF, slot.rect, 4, border_radius=6)
            if slot.book:
                slot.book.rect = slot.rect.inflate(-24, -24)
                self.draw_book(surface, slot.book, slot.book.rect)
            label = fonts["small"].render(slot.label, True, S.ACCENT)
            surface.blit(label, (slot.rect.centerx - label.get_width() // 2, slot.rect.bottom + 8))

        pygame.draw.rect(surface, S.PAPER, CLUE_RECT, border_radius=4)
        inner = CLUE_RECT.inflate(-30, -24)
        if self.selected:
            surface.blit(fonts["body"].render(self.selected.title, True, S.INK), inner.topleft)
            draw_wrapped(surface, f"\u201c{self.selected.clue}\u201d", fonts["body"], S.INK,
                         pygame.Rect(inner.x, inner.y + 32, inner.w, inner.h - 32))
        elif any(b.state != "room" for b in self.game.books):
            draw_wrapped(surface, "Select a book from your inventory to read its clue card. "
                         "Click a shelved book to pick it back up.", fonts["body"], S.INK, inner)
        else:
            draw_wrapped(surface, "Your inventory is empty. Search the other rooms "
                         "for the missing books.", fonts["body"], S.INK, inner)
        self.check_button.draw(surface)


class CollectRoom(RoomScene):
    """A room where books lie around. Click a book to put it in your inventory."""

    def __init__(self, game, data, index):
        super().__init__(game, data, index)
        self.description = data["description"]
        self.furniture = [(f["label"], pygame.Rect(*f["rect"])) for f in data["furniture"]]
        for b in data["books"]:
            book = Book(b["id"], b["title"], tuple(b["color"]), b["slot"], b["clue"],
                        found_in=index)
            book.rect = pygame.Rect(*b["pos"], ROOM_BOOK_W, ROOM_BOOK_H)
            game.books.append(book)

    def room_books(self):
        return [b for b in self.game.books if b.state == "room" and b.found_in == self.index]

    def handle_event(self, event):
        if super().handle_event(event):
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for book in self.room_books():
                if book.rect.collidepoint(event.pos):
                    book.state = "inventory"
                    self.say(f"You picked up \u201c{book.title}\u201d.", S.GOOD)
                    return True
        return False

    def draw_body(self, surface):
        fonts, mouse = self.game.fonts, pygame.mouse.get_pos()
        for label, rect in self.furniture:
            pygame.draw.rect(surface, S.SHELF_DARK, rect, border_radius=6)
            pygame.draw.rect(surface, S.SHELF, rect, 4, border_radius=6)
            text = fonts["small"].render(label, True, S.ACCENT)
            surface.blit(text, (rect.centerx - text.get_width() // 2, rect.bottom - 26))
        books = self.room_books()
        for book in books:
            self.draw_book(surface, book, book.rect, book.rect.collidepoint(mouse))

        pygame.draw.rect(surface, S.PAPER, CLUE_RECT, border_radius=4)
        hint = ("Click a book to pick it up." if books
                else "You've taken everything from this room.")
        draw_wrapped(surface, f"{self.description}\n{hint}", fonts["body"], S.INK,
                     CLUE_RECT.inflate(-30, -24))