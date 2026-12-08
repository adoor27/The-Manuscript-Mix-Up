# The Manuscript Mix-Up

A small, story-driven point-and-click puzzle game built with Python and Pygame CE. Play as the assistant to a missing head librarian: search the library for misplaced books, use the clues left with them, and return each book to its correct shelf.

## About the Game

The Head Librarian has disappeared, and several books have wandered away from their shelves. A letter explains that the missing books are hidden in the Archive and the Rare Books Room. Find all five books, read their clues, and arrange them in the Reading Room to uncover the ending.

## Features

- Three explorable areas: the Reading Room, the Archive, and the Rare Books Room.
- Point-and-click book collection.
- An inventory where you can review each book's clue.
- A five-book shelving puzzle with feedback when you check your placements.
- A room-navigation screen and keyboard shortcuts.
- Introductory and ending story scenes with a typewriter text effect.
- Illustrated backgrounds, furniture, and a warm library-inspired palette.

## Requirements

- Python 3.10 or newer
- `pygame-ce`

## Installation

1. Clone the repository and enter the project folder:

   ```bash
   git clone https://github.com/adoor27/The-Manuscript-Mix-Up.git
   cd The-Manuscript-Mix-Up
   ```

2. (Recommended) Create and activate a virtual environment.

   **Windows**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS / Linux**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the required package:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the Game

From the project directory:

```bash
python main.py
```

On systems where the Python command is `python3`, use `python3 main.py`.

## How to Play

1. Choose **Start** on the title screen.
2. Read the Head Librarian's letter. Click or press **Space** to reveal the full text, then select **Begin**.
3. Visit the Archive and Rare Books Room. Click each book with gold bands to collect it. There are five books to find.
4. Return to the Reading Room.
5. Open the inventory and hover over a book to read its clue.
6. Click a book in the inventory to hold it, then click the shelf slot where it belongs.
7. You can click a book already on a shelf to pick it back up. Placing a book in an occupied slot returns the previous book to your inventory.
8. When all books are on the shelves, click **Check**. All five must be in their correct slots to complete the game.

## Controls

| Input             | Action                                                                           |
| ----------------- | -------------------------------------------------------------------------------- |
| Left mouse button | Click buttons, collect books, select inventory items, and place or pick up books |
| `M`               | Open or close the Move screen                                                    |
| `I`               | Open or close the Inventory                                                      |
| `1` – `3`         | Travel directly to a library room                                                |
| `Esc`             | Close an open menu; otherwise quit the game                                      |
| `Tab`             | Toggle fullscreen                                                                |
| `Space` / `Enter` | Reveal story text; on the title screen, start the game                           |

## Project Structure

```text
The-Manuscript-Mix-Up/
├── assets/
│   ├── backgrounds/       # Room and parchment backgrounds
│   └── furniture/         # Furniture and shelf illustrations
├── data/
│   ├── room1.json         # Reading Room shelf definitions
│   ├── room2.json         # Archive books, furniture, and clues
│   ├── room3.json         # Rare Books Room books, furniture, and clues
│   └── story.json         # Intro letter and ending text
├── scenes/
│   ├── base.py            # Base scene class
│   ├── title.py           # Title screen
│   ├── story.py           # Intro and ending scenes
│   └── library.py         # Exploration, inventory, and shelving
├── ui/
│   ├── button.py          # Reusable button
│   └── text.py            # Font and text-wrapping helpers
├── main.py                # Entry point and game loop
├── settings.py            # Game settings and room order
├── requirements.txt       # Python dependencies
└── README.md
```

## Customization

The room and story content is data-driven:

- `data/room1.json` defines the Reading Room's shelf slots.
- `data/room2.json` and `data/room3.json` define the locations, furniture, books, and clues in the two search rooms.
- `data/story.json` contains the opening letter and ending.
- `settings.py` defines the room order in `ROOM_FILES`, along with display and palette settings.

You can edit these files to change book titles, clues, room descriptions, and story text.

## Built With

- [Python](https://www.python.org/)
- [Pygame CE](https://pyga.me/)

## Repository

[https://github.com/adoor27/The-Manuscript-Mix-Up](https://github.com/adoor27/The-Manuscript-Mix-Up)
