"""Rooms: ShelvingRoom (the Reading Room) and CollectRoom (rooms where books are found)."""
from __future__ import annotations

import random
from dataclasses import dataclass, field

import pygame

import settings as S
from scenes.base import Scene
from ui.button import Button
from ui.text import draw_wrapped, load_font

GAP = 20
SHELF_Y, SLOT_H = 130, 210                   # Reading Room shelf slots
ROOM_BOOK_W, ROOM_BOOK_H = 110, 130          # footprint of a book spot in a collect room
SPINE_W = 40                                 # books in rooms show their spine, this wide
FILLER_COLORS = [tuple(int(v * 0.65) for v in c) for c in
                 [(110, 44, 56), (38, 82, 104), (64, 92, 60), (96, 76, 40), (84, 58, 98)]]
DIALOGUE_BOX = pygame.Rect(40, 490, S.WIDTH - 80, 190)

_IMAGES = {}


def load_image(name, size):
    """Load assets/furniture/<name> scaled to size (cached). Returns None if there is none."""
    key = (name, size)
    if key not in _IMAGES:
        path = S.ASSETS_DIR / "furniture" / name if name else None
        image = None
        if path is not None and path.exists():
            image = pygame.image.load(str(path)).convert_alpha()
            if image.get_size() != size:
                image = pygame.transform.smoothscale(image, size)
        _IMAGES[key] = image
    return _IMAGES[key]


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


def make_fillers(rng, x0, x1, baseline, gap0, gap1):
    """Plain background books filling [x0, x1] except the gap [gap0, gap1] left for the real book.
    Returns (x, y, width, height, color) tuples, all standing on the baseline."""
    spines = []
    for lo, hi in ((x0, gap0), (gap1, x1)):
        x = lo
        while x < hi - 10:
            w = min(rng.randint(18, 30), hi - x)
            if hi - (x + w) < 10:
                w = hi - x                      # absorb a leftover sliver
            h = rng.randint(92, 122)
            spines.append((x, baseline - h, w, h, rng.choice(FILLER_COLORS)))
            x += w + 1
    return spines


class RoomScene(Scene):
    """Shared by every room: header, dialogue box, Move and Inventory screens, win screen."""

    def __init__(self, game, data, index):
        super().__init__(game)
        self.index = index
        self.room_name = data["room_name"]
        self.intro = data["intro"]
        self.background = self.load_background(data.get("background"))
        self.selected: Book | None = None         # the book you are holding
        self.message, self.message_color, self.message_timer = "", S.PAPER, 0.0
        self.overlay = None                       # None, "move" or "inventory"

        small = game.fonts["small"]
        self.move_button = Button("Move", (S.WIDTH - 115, 36), small, size=(110, 40),
                                  on_click=lambda: self.set_overlay("move"))
        self.inventory_button = Button("Inventory", (S.WIDTH - 255, 36), small, size=(150, 40),
                                       on_click=lambda: self.set_overlay("inventory"))
        self.back_button = Button("Back", (S.WIDTH // 2, 590), small, size=(160, 40),
                                  on_click=lambda: self.set_overlay(None))
        self.big_font = load_font(56, bold=True)

    @property
    def menu_open(self):
        """True while the Move or Inventory screen is showing (main.py uses this for Esc)."""
        return self.overlay is not None

    # ---------- helpers ----------
    def load_background(self, filename):
        """Load assets/backgrounds/<filename>, or return None to use the plain color."""
        path = S.ASSETS_DIR / "backgrounds" / filename if filename else None
        if path is None or not path.exists():
            return None
        image = pygame.image.load(str(path)).convert()
        if image.get_size() != (S.WIDTH, S.HEIGHT):
            image = pygame.transform.smoothscale(image, (S.WIDTH, S.HEIGHT))
        return image

    def say(self, text, color=S.PAPER, seconds=3.5):
        self.message, self.message_color, self.message_timer = text, color, seconds

    def set_overlay(self, name):
        self.overlay = name

    def inventory(self):
        return [b for b in self.game.books if b.state == "inventory"]

    def travel(self, index):
        self.overlay = None
        if index != self.index:
            self.game.go_to_room(index)

    def menu_cards(self):
        """Screen rectangle of each room's card on the Move screen."""
        n = len(self.game.rooms)
        w = min(260, (S.WIDTH - 120 - (n - 1) * 24) // n)
        x = (S.WIDTH - (n * w + (n - 1) * 24)) // 2
        return [pygame.Rect(x + i * (w + 24), 215, w, 210) for i in range(n)]

    def inventory_cards(self):
        """(book, rectangle) for each book on the Inventory screen."""
        inv = self.inventory()
        w, h = 150, 190
        x = (S.WIDTH - (len(inv) * w + max(len(inv) - 1, 0) * GAP)) // 2
        return [(book, pygame.Rect(x + i * (w + GAP), 160, w, h)) for i, book in enumerate(inv)]

    # Subclasses override these
    def status_text(self):
        """Short line on this room's card on the Move screen."""
        return ""

    def inventory_hint(self):
        return "Hover over a book to read its clue."

    def on_inventory_click(self, book):
        pass

    def dialogue(self):
        """(speaker tag, text, color) for the dialogue box when no message is showing."""
        return "", "", S.PAPER

    # ---------- events / update ----------
    def handle_event(self, event):
        """Handle input shared by all rooms. Returns True if the event was used."""
        if self.game.won:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.game.start_game()  # play again
            return True
        rooms = self.game.rooms
        if event.type == pygame.KEYDOWN:
            if pygame.K_1 <= event.key <= pygame.K_9 and event.key - pygame.K_1 < len(rooms):
                self.travel(event.key - pygame.K_1)
                return True
            if event.key == pygame.K_m:
                self.overlay = None if self.overlay == "move" else "move"
                return True
            if event.key == pygame.K_i:
                self.overlay = None if self.overlay == "inventory" else "inventory"
                return True
            if event.key == pygame.K_ESCAPE and self.overlay:
                self.overlay = None
                return True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.overlay == "move":
                for i, card in enumerate(self.menu_cards()):
                    if card.collidepoint(event.pos):
                        self.travel(i)
                        return True
                self.back_button.handle_event(event)
                return True
            if self.overlay == "inventory":
                for book, rect in self.inventory_cards():
                    if rect.collidepoint(event.pos):
                        self.on_inventory_click(book)
                        return True
                self.back_button.handle_event(event)
                return True
            if self.move_button.handle_event(event) or self.inventory_button.handle_event(event):
                return True
        return self.overlay is not None  # an open screen blocks everything else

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

    def draw_spine(self, surface, book, rect, highlight=False):
        """A book you can pick up, standing on a shelf. Its gold bands set it apart from fillers."""
        pygame.draw.rect(surface, book.color, rect, border_radius=4)
        pygame.draw.rect(surface, S.ACCENT if highlight else S.INK, rect, 3, border_radius=4)
        for y in (rect.y + 12, rect.bottom - 13):
            pygame.draw.line(surface, S.ACCENT, (rect.x + 5, y), (rect.right - 6, y), 2)

    def draw_body(self, surface):
        """The stage: everything between the header and the dialogue box."""

    def draw_dialogue(self, surface):
        """Visual-novel style text box along the bottom of the screen."""
        fonts, box = self.game.fonts, DIALOGUE_BOX
        speaker, text, color = ("", self.message, self.message_color) if self.message \
            else self.dialogue()
        panel = pygame.Surface((box.w, box.h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (14, 11, 18, 225), pygame.Rect(0, 0, box.w, box.h), border_radius=10)
        surface.blit(panel, box.topleft)
        pygame.draw.rect(surface, S.ACCENT, box, 3, border_radius=10)
        if speaker:
            label = fonts["small"].render(speaker, True, S.INK)
            tag = pygame.Rect(box.x + 24, box.y - 18, label.get_width() + 28, 34)
            pygame.draw.rect(surface, S.ACCENT, tag, border_radius=6)
            surface.blit(label, (tag.x + 14, tag.y + (34 - label.get_height()) // 2))
        draw_wrapped(surface, text, fonts["body"], color,
                     pygame.Rect(box.x + 30, box.y + 28, box.w - 60, box.h - 44))

    def dim(self, surface):
        overlay = pygame.Surface((S.WIDTH, S.HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 8, 14, 225))
        surface.blit(overlay, (0, 0))

    def draw_move_screen(self, surface):
        """Phoenix Wright style 'Where to?' screen: one card per room."""
        fonts, mouse = self.game.fonts, pygame.mouse.get_pos()
        self.dim(surface)
        title = fonts["title"].render("Where to?", True, S.ACCENT)
        surface.blit(title, title.get_rect(center=(S.WIDTH // 2, 150)))
        for i, card in enumerate(self.menu_cards()):
            room, here = self.game.rooms[i], i == self.index
            hover = card.collidepoint(mouse) and not here
            border = S.ACCENT if hover else (S.GOOD if here else S.SHELF)
            pygame.draw.rect(surface, S.SHELF if hover else S.PANEL, card, border_radius=8)
            pygame.draw.rect(surface, border, card, 4, border_radius=8)
            num = self.big_font.render(str(i + 1), True, S.ACCENT)
            surface.blit(num, num.get_rect(center=(card.centerx, card.y + 52)))
            draw_wrapped(surface, room.room_name, fonts["body"], S.PAPER,
                         pygame.Rect(card.x + 14, card.y + 100, card.w - 28, 60), align="center")
            draw_wrapped(surface, "You are here" if here else room.status_text(),
                         fonts["small"], S.GOOD if here else S.PAPER,
                         pygame.Rect(card.x + 14, card.y + 168, card.w - 28, 30), align="center")
        hint = fonts["small"].render(
            "Click a room, press its number, or press Esc to go back.", True, S.PAPER)
        surface.blit(hint, hint.get_rect(center=(S.WIDTH // 2, 470)))
        self.back_button.draw(surface)

    def draw_inventory_screen(self, surface):
        """Your books as cards. Hover to read a clue; in the Reading Room, click to hold one."""
        fonts, mouse = self.game.fonts, pygame.mouse.get_pos()
        self.dim(surface)
        title = fonts["title"].render("Inventory", True, S.ACCENT)
        surface.blit(title, title.get_rect(center=(S.WIDTH // 2, 105)))
        hovered = None
        for book, rect in self.inventory_cards():
            over = rect.collidepoint(mouse)
            hovered = book if over else hovered
            self.draw_book(surface, book, rect, highlight=over or book is self.selected)
            if book is self.selected:
                tag = fonts["small"].render("Holding", True, S.ACCENT)
                surface.blit(tag, tag.get_rect(center=(rect.centerx, rect.bottom + 16)))

        panel = pygame.Rect(60, 390, S.WIDTH - 120, 120)
        pygame.draw.rect(surface, S.PAPER, panel, border_radius=4)
        inner = panel.inflate(-30, -24)
        if hovered:
            surface.blit(fonts["body"].render(hovered.title, True, S.INK), inner.topleft)
            draw_wrapped(surface, f"\u201c{hovered.clue}\u201d", fonts["body"], S.INK,
                         pygame.Rect(inner.x, inner.y + 30, inner.w, inner.h - 30))
        elif self.inventory():
            draw_wrapped(surface, self.inventory_hint(), fonts["body"], S.INK, inner)
        else:
            draw_wrapped(surface, "Your inventory is empty. Search the other rooms "
                         "for the missing books.", fonts["body"], S.INK, inner)
        hint = fonts["small"].render("Press I or Esc to close.", True, S.PAPER)
        surface.blit(hint, hint.get_rect(center=(S.WIDTH // 2, 540)))
        self.back_button.draw(surface)

    def draw(self, surface):
        fonts = self.game.fonts
        if self.background:
            surface.blit(self.background, (0, 0))
        else:
            surface.fill(S.BG)
        surface.blit(fonts["title"].render(self.room_name, True, S.ACCENT), (60, 20))
        draw_wrapped(surface, self.intro, fonts["small"], S.PAPER,
                     pygame.Rect(60, 62, S.WIDTH - 120, 24))

        self.draw_body(surface)
        self.draw_dialogue(surface)
        self.inventory_button.text = f"Inventory ({len(self.inventory())})"
        self.move_button.draw(surface)
        self.inventory_button.draw(surface)

        if self.overlay == "move":
            self.draw_move_screen(surface)
        elif self.overlay == "inventory":
            self.draw_inventory_screen(surface)

        if self.game.won:
            self.dim(surface)
            for text, font, color, y in [
                ("Every book is home.", fonts["title"], S.ACCENT, 290),
                ("Press R to play again or ESC to quit.", fonts["body"], S.PAPER, 350),
            ]:
                img = font.render(text, True, color)
                surface.blit(img, (S.WIDTH // 2 - img.get_width() // 2, y))


class ShelvingRoom(RoomScene):
    """The Reading Room: hold a book from your inventory, click a shelf, then press Check."""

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
        self.slot_image = load_image(data.get("slot_image"), (slot_w, SLOT_H))
        self.check_button = Button("Check", (S.WIDTH // 2, 430), game.fonts["small"],
                                   size=(200, 44), on_click=self.check)

    # ---------- logic ----------
    def status_text(self):
        shelved = sum(b.state == "shelf" for b in self.game.books)
        return f"{shelved} of {len(self.game.books)} books shelved"

    def inventory_hint(self):
        return "Click a book to hold it, then click a shelf to place it."

    def on_inventory_click(self, book):
        self.selected = None if self.selected is book else book
        self.overlay = None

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
                         "Keep trying.", S.ACCENT, 4.5)

    def dialogue(self):
        if self.selected:
            return self.selected.title, f"\u201c{self.selected.clue}\u201d", S.PAPER
        if any(b.state != "room" for b in self.game.books):
            return "", ("Open the inventory to hold a book, then click a shelf to place it. "
                        "Click a shelved book to pick it back up. Press Check when every "
                        "book is shelved."), S.PAPER
        return "", ("The shelves are empty. The missing books must be somewhere else "
                    "in the library."), S.PAPER

    # ---------- events ----------
    def handle_event(self, event):
        if super().handle_event(event):
            return True
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False
        if self.check_button.handle_event(event):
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
            if self.slot_image:
                surface.blit(self.slot_image, slot.rect.topleft)
                if hover:
                    pygame.draw.rect(surface, S.ACCENT, slot.rect, 4, border_radius=6)
            else:
                pygame.draw.rect(surface, S.SHELF_DARK, slot.rect, border_radius=6)
                pygame.draw.rect(surface, S.ACCENT if hover else S.SHELF, slot.rect, 4, border_radius=6)
            if slot.book:
                slot.book.rect = slot.rect.inflate(-24, -24)
                self.draw_book(surface, slot.book, slot.book.rect)
            label = fonts["small"].render(slot.label, True, S.ACCENT)
            surface.blit(label, (slot.rect.centerx - label.get_width() // 2, slot.rect.bottom + 8))
        self.check_button.draw(surface)


class CollectRoom(RoomScene):
    """A room where books lie around. Click a book to put it in your inventory."""

    def __init__(self, game, data, index):
        super().__init__(game, data, index)
        self.description = data["description"]
        self.furniture = [(f["label"], pygame.Rect(*f["rect"]),
                           load_image(f.get("image"), (f["rect"][2], f["rect"][3])))
                          for f in data["furniture"]]
        for b in data["books"]:
            book = Book(b["id"], b["title"], tuple(b["color"]), b["slot"], b["clue"],
                        found_in=index)
            x, y = b["pos"]
            book.rect = pygame.Rect(x + (ROOM_BOOK_W - SPINE_W) // 2, y, SPINE_W, ROOM_BOOK_H)
            game.books.append(book)
        # filler books on each piece of furniture that has a "shelf" range
        by_id = {bk.id: bk for bk in game.books}
        self.fillers = []
        for i, f in enumerate(data["furniture"]):
            fx, fy, fw, fh = f["rect"]
            for b in data["books"]:
                cx, cy = b["pos"][0] + ROOM_BOOK_W // 2, b["pos"][1] + ROOM_BOOK_H // 2
                if "shelf" in f and fx <= cx < fx + fw and fy <= cy < fy + fh:
                    grab = by_id[b["id"]].rect
                    for x, y, w, h, color in make_fillers(random.Random(index * 31 + i),
                                                          fx + f["shelf"][0], fx + f["shelf"][1],
                                                          grab.bottom, grab.x - 2, grab.right + 2):
                        self.fillers.append((pygame.Rect(x, y, w, h), color))

    def status_text(self):
        n = len(self.room_books())
        return f"{n} book{'s' if n != 1 else ''} to find" if n else "Nothing left to find"

    def room_books(self):
        return [b for b in self.game.books if b.state == "room" and b.found_in == self.index]

    def dialogue(self):
        mouse = pygame.mouse.get_pos()
        for book in self.room_books():
            if book.rect.collidepoint(mouse):
                return book.title, "Click to pick it up.", S.PAPER
        hint = ("Click a book with gold bands to pick it up." if self.room_books()
                else "You've taken everything from this room.")
        return "", f"{self.description}\n{hint}", S.PAPER

    def handle_event(self, event):
        if super().handle_event(event):
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for book in self.room_books():
                if book.rect.collidepoint(event.pos):
                    book.state = "inventory"
                    self.say(f"You picked up \u201c{book.title}\u201d.", S.GOOD)
                    return True
            if any(rect.collidepoint(event.pos) for rect, _ in self.fillers):
                self.say("That's not one of the missing books.")
                return True
        return False

    def draw_body(self, surface):
        fonts, mouse = self.game.fonts, pygame.mouse.get_pos()
        for label, rect, image in self.furniture:
            if image:
                surface.blit(image, rect.topleft)
            else:
                pygame.draw.rect(surface, S.SHELF_DARK, rect, border_radius=6)
                pygame.draw.rect(surface, S.SHELF, rect, 4, border_radius=6)
            text = fonts["small"].render(label, True, S.ACCENT)
            surface.blit(text, (rect.centerx - text.get_width() // 2, rect.bottom - 26))
        for rect, color in self.fillers:
            pygame.draw.rect(surface, color, rect, border_radius=3)
            pygame.draw.rect(surface, S.INK, rect, 2, border_radius=3)
            light = tuple(min(255, int(v * 1.4)) for v in color)
            pygame.draw.line(surface, light, (rect.x + 4, rect.y + 6), (rect.x + 4, rect.bottom - 6), 1)
        for book in self.room_books():
            self.draw_spine(surface, book, book.rect, book.rect.collidepoint(mouse))
