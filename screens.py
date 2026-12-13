# Home, level select and result screens

import assets
import levels
import settings
import ui

MIDDLE = settings.WIDTH / 2
COLORS = {"Easy": settings.GREEN, "Medium": settings.YELLOW,
          "Hard": settings.RED}


def sound_button(canvas, redraw):
    def toggle():
        assets.toggle_sound()
        redraw()

    words = "SOUND: ON" if assets.sound_on else "SOUND: OFF"
    ui.button(canvas, "sound", 920, 36, 130, 34, words, toggle,
              settings.PANEL, settings.PANEL_HOVER, 10)


def home(canvas, progress, play, choose):
    canvas.delete("all")

    ui.text(canvas, MIDDLE, 110, "MEMORY MASTERS", 46)
    ui.text(canvas, MIDDLE, 165, "20 levels  •  power-ups  •  traps", 15,
            settings.MUTED, False)

    # Three theme boxes
    samples = {"Easy": "apple", "Medium": "panda", "Hard": "rocket"}
    for i, name in enumerate(samples):
        x = 250 + i * 250
        ui.rounded(canvas, x - 110, 215, x + 110, 385, 22, settings.PANEL)
        canvas.create_image(x, 265, image=assets.image(samples[name]))
        ui.text(canvas, x, 325, name.upper(), 15, COLORS[name])
        ui.text(canvas, x, 355, levels.THEME_NAMES[name], 11,
                settings.MUTED, False)

    stars = sum(progress["stars"].values())
    ui.text(canvas, MIDDLE, 425, f"★ {stars} / {levels.TOTAL * 3} stars",
            14, settings.YELLOW)

    ui.button(canvas, "play", MIDDLE, 495, 260, 56,
              f"PLAY LEVEL {progress['unlocked']}",
              lambda: play(progress["unlocked"]), size=16)
    ui.button(canvas, "choose", MIDDLE, 570, 260, 48, "SELECT LEVEL", choose,
              settings.PANEL, settings.PANEL_HOVER)

    sound_button(canvas, lambda: home(canvas, progress, play, choose))


def level_select(canvas, progress, play, back):
    canvas.delete("all")
    ui.text(canvas, MIDDLE, 60, "SELECT LEVEL", 30)

    for number in range(1, levels.TOTAL + 1):
        row, column = divmod(number - 1, 5)
        x = 220 + column * 140
        y = 160 + row * 110
        difficulty = levels.get_level(number)["difficulty"]

        # All levels are open, the player can choose any one
        count = progress["stars"].get(str(number), 0)
        name = f"level{number}"
        ui.button(canvas, name, x, y, 118, 88, "",
                  lambda number=number: play(number),
                  settings.PANEL, settings.PANEL_HOVER)
        ui.text(canvas, x, y - 16, str(number), 22,
                COLORS[difficulty], tags=name)
        ui.text(canvas, x, y + 22, "★" * count + "☆" * (3 - count), 13,
                settings.YELLOW, tags=name)

    ui.text(canvas, MIDDLE, 585,
            "1-7 Easy     8-14 Medium     15-20 Hard", 12, settings.MUTED)
    ui.button(canvas, "back", MIDDLE, 638, 180, 42, "BACK", back)
    sound_button(canvas, lambda: level_select(canvas, progress, play, back))


def result(canvas, won, title, message, stars, score, buttons):
    # buttons = list of (words, command)
    canvas.delete("all")
    ui.rounded(canvas, 260, 45, 740, 635, 30, settings.PANEL)

    canvas.create_image(MIDDLE, 135, image=assets.image(
        "happy" if won else "sad"))
    ui.text(canvas, MIDDLE, 235, title, 30,
            settings.GREEN if won else settings.RED)
    ui.text(canvas, MIDDLE, 285, message, 14, settings.MUTED, False)

    if won:
        ui.text(canvas, MIDDLE, 340, "★ " * stars + "☆ " * (3 - stars), 34,
                settings.YELLOW)
    ui.text(canvas, MIDDLE, 400, f"SCORE  {score}", 20)

    for i, (words, command) in enumerate(buttons):
        color = settings.PRIMARY if i == 0 else settings.PANEL_HOVER
        ui.button(canvas, f"result{i}", MIDDLE, 465 + i * 60, 260, 46,
                  words, command, color, settings.PRIMARY_HOVER)
