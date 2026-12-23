# ModulaFluor firmware - display, buttons, menus, number editor, text pager.
import time
import board
import displayio
import terminalio
from adafruit_pybadger import pybadger
from adafruit_display_text import label
from mf.core import ui, ascii_text

LOGO_PATH = "/assets/pak_fluoroquant_logo.bmp"
COLS = 26
ROWS = 7

display = board.DISPLAY
group = displayio.Group()
_labels = []
for _i in range(ROWS):
    _label = label.Label(terminalio.FONT, text="", color=0xFFFFFF, x=3, y=8 + _i * 17)
    group.append(_label)
    _labels.append(_label)
display.root_group = group


def show_lines(lines):
    for index in range(ROWS):
        text = lines[index] if index < len(lines) else ""
        _labels[index].text = ascii_text(text)[:COLS]


def splash(title):
    try:
        bitmap = displayio.OnDiskBitmap(LOGO_PATH)
        tile = displayio.TileGrid(
            bitmap, pixel_shader=bitmap.pixel_shader,
            x=max(0, (display.width - bitmap.width) // 2),
            y=max(0, (display.height - bitmap.height) // 2 - 8))
        page = displayio.Group()
        page.append(tile)
        page.append(label.Label(terminalio.FONT, text=title, color=0xFFFFFF,
                                x=12, y=display.height - 18))
        display.root_group = page
        time.sleep(2)
    except Exception as error:
        print("Logo display error:", error)
    display.root_group = group


def button_down(name):
    return bool(getattr(pybadger.button, name))


def wait_for_button(names=("up", "down", "left", "right", "a", "b")):
    while True:
        for name in names:
            if button_down(name):
                while button_down(name):
                    time.sleep(0.02)
                time.sleep(0.10)
                return name
        time.sleep(0.02)


def show_message(lines):
    show_lines(lines[:ROWS])
    wait_for_button()


def ask(lines, keys=("a", "b")):
    show_lines(lines)
    return wait_for_button(keys)


def draw_menu(title, entries, selection, hint=None):
    first = max(0, min(selection - 2, max(0, len(entries) - 5)))
    rows = [title]
    for index in range(first, min(first + 5, len(entries))):
        rows.append((">" if index == selection else " ") + " " + entries[index])
    while len(rows) < 6:
        rows.append("")
    rows.append(hint if hint is not None else ui("U/D move  A select", "O/U Navi  A waehlen"))
    show_lines(rows)


def choose(title, entries, selection=0):
    """Return the selected index, or None for B."""
    if not entries:
        return None
    selection = min(selection, len(entries) - 1)
    while True:
        draw_menu(title, entries, selection)
        key = wait_for_button()
        if key == "up":
            selection = (selection - 1) % len(entries)
        elif key == "down":
            selection = (selection + 1) % len(entries)
        elif key == "b":
            return None
        elif key in ("a", "right"):
            return selection


def edit_number(title, value, minimum, maximum, decimals=2):
    value = float(value)
    steps = (1000.0, 100.0, 10.0, 1.0, 0.1, 0.01, 0.001)
    step_index = 3
    pattern = "{:0." + str(decimals) + "f}"
    while True:
        show_lines([title, ui("Value: ", "Wert: ") + pattern.format(value),
                    ui("Step: ", "Schritt: ") + str(steps[step_index]),
                    ui("L/R: step size", "L/R: Schrittweite"),
                    ui("U/D: change value", "O/U: Wert aendern"),
                    ui("A: save", "A: speichern"), ui("B: cancel", "B: Abbruch")])
        key = wait_for_button()
        if key == "left":
            step_index = min(len(steps) - 1, step_index + 1)
        elif key == "right":
            step_index = max(0, step_index - 1)
        elif key == "up":
            value = min(maximum, value + steps[step_index])
        elif key == "down":
            value = max(minimum, value - steps[step_index])
        elif key == "a":
            return round(value, decimals)
        elif key == "b":
            return None


def wrap(text, width=COLS, indent=""):
    words = ascii_text(text).split()
    lines = []
    line = ""
    for word in words:
        while len(word) > width:
            if line:
                lines.append(line)
                line = ""
            lines.append(word[:width])
            word = word[width:]
        candidate = word if not line else line + " " + word
        if len(candidate) <= width:
            line = candidate
        else:
            lines.append(line)
            line = indent + word
    if line:
        lines.append(line)
    return lines or [""]


def pager(title, lines):
    """Scroll through text lines; U/D scroll, L/R page, A or B back."""
    body = ROWS - 2
    top = 0
    last = max(0, len(lines) - body)
    while True:
        rows = [title]
        rows.extend(lines[top:top + body])
        while len(rows) < ROWS - 1:
            rows.append("")
        rows.append("{}/{} ".format(min(top + body, len(lines)), len(lines))
                    + ui("U/D scroll B back", "O/U blaettern B zur."))
        show_lines(rows)
        key = wait_for_button()
        if key == "up":
            top = max(0, top - 1)
        elif key == "down":
            top = min(last, top + 1)
        elif key == "left":
            top = max(0, top - body)
        elif key == "right":
            top = min(last, top + body)
        else:
            return
