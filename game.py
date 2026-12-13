# Game logic: board, preview, matching, power-ups, trap and timer

import math
import random
import time

import assets
import levels
import screens
import settings
import storage
import ui

root = None
canvas = None
progress = {}

level = {}
state = "menu"        # menu, preview, playing, finished
cards = []            # picture name of every card
face_up = []          # True if a card is open
positions = []        # (x, y) center of every card
size = 100            # card width and height
flipped = []          # open cards waiting for a match
matched = []
moves_left = 0
moves_used = 0
score = 0
end_time = 0
shake_x = 0
jobs = []             # pending root.after() jobs


# ---------- Helpers ----------

def later(delay, function):
    jobs.append(root.after(delay, function))


def cancel_jobs():
    for job in jobs:
        root.after_cancel(job)
    jobs.clear()


def start(window, board):
    global root, canvas, progress
    root = window
    canvas = board
    progress = storage.load()
    show_home()


def show_home():
    global state
    cancel_jobs()
    state = "menu"
    screens.home(canvas, progress, start_level, show_levels)


def show_levels():
    global state
    cancel_jobs()
    state = "menu"
    screens.level_select(canvas, progress, start_level, show_home)


# ---------- Building a level ----------

def start_level(number):
    global level, state, cards, face_up, flipped, matched
    global moves_left, moves_used, score, shake_x

    cancel_jobs()
    level = levels.get_level(number)
    cards = levels.make_cards(level)
    random.shuffle(cards)

    face_up = [True] * len(cards)
    flipped = []
    matched = []
    moves_left = level["moves"]
    moves_used = 0
    score = 0
    shake_x = 0
    state = "preview"

    draw_screen()

    begin = time.time()
    later(settings.SHUFFLE_START, lambda: shuffle_preview(begin))
    later(settings.PREVIEW_TIME, finish_preview)


def make_positions(count):
    # Returns the card size and the center of every card
    if count <= 10:
        rows = 2
    elif count <= 18 or count == 21:
        rows = 3
    else:
        rows = 4
    columns = math.ceil(count / rows)
    gap = 12
    side = min(130, (440 - gap * (rows - 1)) // rows,
               (940 - gap * (columns - 1)) // columns)

    top = 400 - (rows * side + (rows - 1) * gap) / 2
    places = []
    for i in range(count):
        row, column = divmod(i, columns)
        in_row = min(columns, count - row * columns)
        left = 500 - (in_row * side + (in_row - 1) * gap) / 2
        places.append((left + column * (side + gap) + side / 2,
                       top + row * (side + gap) + side / 2))
    return side, places


def stat_box(x, title, tag, value):
    ui.rounded(canvas, x - 78, 62, x + 78, 124, 16, settings.PANEL)
    ui.text(canvas, x, 79, title, 9, settings.MUTED)
    ui.text(canvas, x, 104, value, 18, tags=tag)


def draw_screen():
    global size, positions
    canvas.delete("all")

    ui.text(canvas, 500, 30, f"LEVEL {level['number']}  •  "
            f"{levels.THEME_NAMES[level['difficulty']].upper()}", 18,
            screens.COLORS[level["difficulty"]])
    screens.sound_button(canvas, redraw_sound)

    stat_box(245, "SCORE", "score", "0")
    stat_box(415, "MOVES LEFT", "moves", str(moves_left))
    stat_box(585, "TIME", "time", str(level["time"]))
    stat_box(755, "PAIRS", "pairs", f"0/{(len(cards)) // 2}")

    # Time bar
    ui.rounded(canvas, 170, 134, 830, 144, 5, settings.PANEL)
    canvas.create_rectangle(170, 134, 830, 144, fill=settings.GREEN,
                            outline="", tags="bar")

    ui.text(canvas, 500, 162, "Remember the cards!", 13, settings.GREEN,
            tags="message")

    size, positions = make_positions(len(cards))
    for i in range(len(cards)):
        draw_card(i)

    ui.button(canvas, "restart", 420, 652, 140, 36, "RESTART",
              lambda: start_level(level["number"]))
    ui.button(canvas, "levels", 580, 652, 140, 36, "LEVELS", show_levels,
              settings.PANEL, settings.PANEL_HOVER)


def redraw_sound():
    canvas.delete("sound")
    screens.sound_button(canvas, redraw_sound)


# ---------- Cards ----------

def draw_card(index, width=1.0):
    # width goes from 1 to 0 and back to 1 to make the flip effect
    tag = f"card{index}"
    canvas.delete(tag)

    x, y = positions[index]
    x += shake_x
    half_w = size * width / 2
    half_h = size / 2

    if not face_up[index]:
        color = settings.PRIMARY
    elif index in matched:
        color = settings.GREEN
    elif cards[index] == "bomb":
        color = settings.RED
    else:
        color = settings.WHITE

    ui.rounded(canvas, x - half_w, y - half_h + 5, x + half_w,
               y + half_h + 5, 18, settings.SHADOW, tag)
    ui.rounded(canvas, x - half_w, y - half_h, x + half_w, y + half_h, 18,
               color, tag)

    if width > 0.6:
        if face_up[index]:
            canvas.create_image(x, y, image=assets.image(cards[index]),
                                tags=tag)
        else:
            ui.text(canvas, x, y, "?", int(size / 4), tags=tag)

    canvas.tag_bind(tag, "<Button-1>", lambda event: select_card(index))


def flip(index, show, step=0):
    widths = [0.6, 0.2, 0.2, 0.6, 1.0]
    if step == 2:
        face_up[index] = show
    draw_card(index, widths[step])
    if step < len(widths) - 1:
        later(30, lambda: flip(index, show, step + 1))


def draw_all():
    for i in range(len(cards)):
        draw_card(i)


# ---------- Preview ----------

def shuffle_preview(begin):
    if state != "preview":
        return
    if (time.time() - begin) * 1000 < settings.SHUFFLE_END:
        canvas.itemconfig("message", text="Shuffling...")
        random.shuffle(cards)
        draw_all()
        later(settings.SHUFFLE_SPEED, lambda: shuffle_preview(begin))
    else:
        canvas.itemconfig("message", text="Remember the cards!")


def finish_preview():
    global state, end_time
    state = "playing"
    end_time = time.time() + level["time"]
    canvas.itemconfig("message", text="Find the matching pairs!")
    for i in range(len(cards)):
        flip(i, False)
    update_timer()


# ---------- Playing ----------

def update_timer():
    if state != "playing":
        return

    left = end_time - time.time()
    if left <= 0:
        game_over("Time is up!")
        return

    color = settings.RED if left <= 10 else settings.GREEN
    part = min(1, left / level["time"])
    canvas.coords("bar", 170, 134, 170 + 660 * part, 144)
    canvas.itemconfig("bar", fill=color)
    canvas.itemconfig("time", text=str(math.ceil(left)),
                      fill=settings.RED if left <= 10 else settings.WHITE)
    later(100, update_timer)


def update_stats():
    canvas.itemconfig("score", text=str(score))
    canvas.itemconfig("moves", text=str(max(0, moves_left)))
    canvas.itemconfig("pairs", text=f"{len(matched) // 2}/{len(cards) // 2}")


def select_card(index):
    global moves_left, moves_used

    if state != "playing" or face_up[index] or index in flipped:
        return
    if len(flipped) == 2:
        return

    if cards[index] == "bomb":
        hit_bomb(index)
        return

    assets.play("click")
    flipped.append(index)
    face_up[index] = True
    flip(index, True)

    if len(flipped) == 2:
        moves_left -= 1
        moves_used += 1
        update_stats()
        later(250, check_pair)


def check_pair():
    global moves_left, score, end_time

    first, second = flipped

    if cards[first] == cards[second]:
        matched.extend(flipped)
        flipped.clear()
        score += settings.MATCH_POINTS
        draw_card(first)
        draw_card(second)

        if cards[first] == "hourglass":
            end_time += settings.TIME_BONUS
            assets.play("bonus")
            floating(f"+{settings.TIME_BONUS}s!", settings.YELLOW)
        elif cards[first] == "plus":
            moves_left += settings.MOVE_BONUS
            assets.play("bonus")
            floating(f"+{settings.MOVE_BONUS} Moves!", settings.GREEN)
        else:
            assets.play("match")
    else:
        assets.play("wrong")
        later(settings.HIDE_DELAY, hide_wrong)

    update_stats()
    check_end()


def hide_wrong():
    for index in flipped:
        flip(index, False)
    flipped.clear()


def hit_bomb(index):
    global moves_left, moves_used

    moves_left -= 1
    moves_used += 1
    face_up[index] = True
    draw_card(index)
    assets.play("bomb")
    floating("BOOM!  -1 Move", settings.RED)
    update_stats()
    shake([14, -14, 12, -12, 8, -8, 0])
    later(settings.BOMB_DELAY, lambda: flip(index, False))
    check_end()


def shake(steps):
    global shake_x
    shake_x = steps[0]
    draw_all()
    if len(steps) > 1:
        later(40, lambda: shake(steps[1:]))


def floating(words, color, step=0):
    canvas.delete("float")
    if step >= 25:
        return
    y = 390 - step * 4
    ui.text(canvas, 502, y + 2, words, 34, settings.SHADOW, tags="float")
    ui.text(canvas, 500, y, words, 34, color, tags="float")
    later(40, lambda: floating(words, color, step + 1))


# ---------- End of level ----------

def check_end():
    global state

    needed = len(cards) - (1 if level["bomb"] else 0)

    if len(matched) == needed:
        state = "finished"
        later(1000, win)
    elif moves_left <= 0:
        state = "finished"
        later(1000, lambda: game_over("No moves left!"))


def win():
    global score
    cancel_jobs()

    seconds = max(0, int(end_time - time.time()))
    score += seconds * 2 + moves_left * 5

    pairs = len(matched) // 2
    if moves_used <= pairs + 3:
        stars = 3
    elif moves_used <= pairs + 6:
        stars = 2
    else:
        stars = 1

    number = level["number"]
    best = progress["stars"].get(str(number), 0)
    progress["stars"][str(number)] = max(best, stars)
    progress["unlocked"] = max(progress["unlocked"],
                               min(number + 1, levels.TOTAL))
    storage.save(progress)

    buttons = []
    if number < levels.TOTAL:
        buttons.append(("NEXT LEVEL", lambda: start_level(number + 1)))
        title, message = "LEVEL COMPLETE!", f"Level {number} cleared"
    else:
        title, message = "YOU ARE A MASTER!", "All 20 levels cleared"
    buttons.append(("PLAY AGAIN", lambda: start_level(number)))
    buttons.append(("LEVELS", show_levels))

    assets.play("win")
    screens.result(canvas, True, title, message, stars, score, buttons)


def game_over(reason):
    global state
    cancel_jobs()
    state = "finished"
    assets.play("lose")
    screens.result(canvas, False, "GAME OVER", reason, 0, score, [
        ("TRY AGAIN", lambda: start_level(level["number"])),
        ("LEVELS", show_levels),
        ("HOME", show_home),
    ])
