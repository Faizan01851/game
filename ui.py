# Drawing helpers: rounded boxes and buttons on the canvas

import assets
import settings


def rounded(canvas, x1, y1, x2, y2, radius, color, tags=""):
    # A smooth polygon that looks like a rectangle with round corners
    r = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
              x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
              x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
              x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
    return canvas.create_polygon(points, smooth=True, fill=color,
                                 outline="", tags=tags)


def text(canvas, x, y, words, size, color=settings.WHITE, bold=True,
         tags=""):
    return canvas.create_text(x, y, text=words, fill=color,
                              font=settings.font(size, bold), tags=tags)


def button(canvas, name, x, y, width, height, words, command,
           color=settings.PRIMARY, hover=settings.PRIMARY_HOVER, size=13):
    # (x, y) is the center of the button. name must be unique on screen.
    x1, y1 = x - width / 2, y - height / 2
    x2, y2 = x + width / 2, y + height / 2
    rounded(canvas, x1, y1 + 4, x2, y2 + 4, 14, settings.SHADOW, name)
    face = rounded(canvas, x1, y1, x2, y2, 14, color, name)
    text(canvas, x, y, words, size, tags=name)

    def enter(event):
        canvas.itemconfig(face, fill=hover)
        canvas.config(cursor="hand2")

    def leave(event):
        canvas.itemconfig(face, fill=color)
        canvas.config(cursor="")

    def click(event):
        canvas.config(cursor="")
        assets.play("click")
        command()

    canvas.tag_bind(name, "<Enter>", enter)
    canvas.tag_bind(name, "<Leave>", leave)
    canvas.tag_bind(name, "<Button-1>", click)
