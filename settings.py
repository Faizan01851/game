# General settings: window, colors, fonts and timing

TITLE = "Memory Masters"
WIDTH = 1000
HEIGHT = 680

# Colors
BG = "#0F1226"
PANEL = "#1B1F3B"
PANEL_HOVER = "#272C52"
PRIMARY = "#7C5CFF"
PRIMARY_HOVER = "#9880FF"
WHITE = "#FFFFFF"
MUTED = "#9AA0C3"
GREEN = "#34D399"
YELLOW = "#FBBF24"
RED = "#F87171"
SHADOW = "#080A17"


def font(size, bold=True):
    return ("Segoe UI", size, "bold" if bold else "normal")


# Timing (milliseconds)
PREVIEW_TIME = 5000      # cards stay open at the start
SHUFFLE_START = 2000
SHUFFLE_END = 4000
SHUFFLE_SPEED = 350
HIDE_DELAY = 800         # wrong pair stays open
BOMB_DELAY = 1000

# Power-ups
TIME_BONUS = 10          # seconds
MOVE_BONUS = 3
MATCH_POINTS = 10
