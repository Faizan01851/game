# Memory Masters - run this file:  python main.py

import tkinter as tk

import game
import settings


def main():
    root = tk.Tk()
    root.title(settings.TITLE)
    root.geometry(f"{settings.WIDTH}x{settings.HEIGHT}")
    root.configure(bg=settings.BG)
    try:
        root.state("zoomed")      # maximized window on Windows
    except tk.TclError:
        pass

    # One canvas in the middle of the window draws everything
    canvas = tk.Canvas(root, width=settings.WIDTH, height=settings.HEIGHT,
                       bg=settings.BG, highlightthickness=0)
    canvas.place(relx=0.5, rely=0.5, anchor="center")

    game.start(root, canvas)
    root.mainloop()


if __name__ == "__main__":
    main()
