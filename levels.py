# All 20 levels. Change a row to make a level easier or harder.

THEMES = {
    "Easy": ["apple", "pizza", "burger", "icecream",
             "watermelon", "donut", "strawberry", "grapes"],
    "Medium": ["rose", "butterfly", "panda", "blossom",
               "sunflower", "cat", "dog", "rabbit"],
    "Hard": ["rocket", "planet", "earth", "alien",
             "soccer", "gamepad", "panda", "butterfly"],
}

THEME_NAMES = {
    "Easy": "Fruits & Food",
    "Medium": "Animals & Flowers",
    "Hard": "Space & Sports",
}

# (difficulty, picture pairs, special pairs, bomb, time, moves)
TABLE = [
    ("Easy", 3, 0, False, 30, 8),        # Level 1
    ("Easy", 4, 0, False, 30, 10),
    ("Easy", 4, 0, False, 25, 9),
    ("Easy", 5, 0, False, 35, 12),
    ("Easy", 6, 0, False, 40, 14),
    ("Easy", 7, 0, False, 45, 16),
    ("Easy", 8, 0, False, 50, 18),
    ("Medium", 5, 1, False, 45, 15),     # Level 8
    ("Medium", 5, 1, False, 40, 14),
    ("Medium", 6, 1, False, 50, 16),
    ("Medium", 6, 2, False, 55, 18),
    ("Medium", 7, 2, False, 65, 20),
    ("Medium", 7, 2, False, 60, 19),
    ("Medium", 8, 2, False, 70, 22),
    ("Hard", 6, 2, True, 55, 18),        # Level 15
    ("Hard", 7, 2, True, 60, 20),
    ("Hard", 7, 2, True, 55, 19),
    ("Hard", 8, 2, True, 70, 22),
    ("Hard", 8, 2, True, 65, 21),
    ("Hard", 8, 2, True, 60, 20),        # Level 20
]

TOTAL = len(TABLE)


def get_level(number):
    difficulty, pairs, specials, bomb, seconds, moves = TABLE[number - 1]
    return {
        "number": number,
        "difficulty": difficulty,
        "pairs": pairs,
        "specials": specials,
        "bomb": bomb,
        "time": seconds,
        "moves": moves,
    }


def make_cards(level):
    pictures = THEMES[level["difficulty"]][:level["pairs"]]

    # One special pair: time on even levels, moves on odd levels
    if level["specials"] == 2:
        pictures += ["hourglass", "plus"]
    elif level["specials"] == 1:
        pictures.append("hourglass" if level["number"] % 2 == 0 else "plus")

    cards = pictures * 2
    if level["bomb"]:
        cards.append("bomb")      # the trap card has no pair
    return cards
