# Pictures and sounds

import os
import tkinter as tk

try:
    import winsound          # built into Python on Windows
except ImportError:
    winsound = None

FOLDER = os.path.dirname(os.path.abspath(__file__))
images = {}
sound_on = True


def image(name):
    if name not in images:
        path = os.path.join(FOLDER, "images", name + ".png")
        images[name] = tk.PhotoImage(file=path)
    return images[name]


def play(name):
    if winsound and sound_on:
        path = os.path.join(FOLDER, "sounds", name + ".wav")
        # SND_ASYNC: the game keeps running while the sound plays
        winsound.PlaySound(path, winsound.SND_FILENAME |
                           winsound.SND_ASYNC | winsound.SND_NODEFAULT)


def toggle_sound():
    global sound_on
    sound_on = not sound_on
