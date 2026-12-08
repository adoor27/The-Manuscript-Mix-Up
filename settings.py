"""Global constants for The Manuscript Mix-Up."""
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

TITLE = "The Manuscript Mix-Up"
WIDTH, HEIGHT = 1000, 700
FPS = 60

# Limited palette: warm, dusty library tones
BG = (28, 24, 32)
PANEL = (44, 38, 50)
SHELF = (74, 54, 42)
SHELF_DARK = (50, 37, 30)
PAPER = (240, 230, 205)
INK = (40, 32, 28)
ACCENT = (212, 160, 70)
GOOD = (140, 190, 130)
BAD = (214, 100, 96)

# Room data files, in the order the rooms are numbered
ROOM_FILES = ["room1.json", "room2.json", "room3.json"]