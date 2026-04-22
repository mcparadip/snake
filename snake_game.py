import curses
import random
import time


BOX_H = 22
BOX_W = 52
TICK_MS = 120


def init_colors():
    curses.start_color()
    curses.use_default_colors()
    colors = {
        "border": 1,
        "title": 2,
        "snake": 3,
        "head": 4,
        "food": 5,
        "muted": 6,
        "score": 7,
        "shadow": 8,
    }
    curses.init_pair(colors["border"], curses.COLOR_CYAN, -1)
    curses.init_pair(colors["title"], curses.COLOR_YELLOW, -1)
    curses.init_pair(colors["snake"], curses.COLOR_GREEN, -1)
    curses.init_pair(colors["head"], curses.COLOR_BLACK, curses.COLOR_GREEN)
    curses.init_pair(colors["food"], curses.COLOR_RED, -1)
    curses.init_pair(colors["muted"], curses.COLOR_WHITE, -1)
    curses.init_pair(colors["score"], curses.COLOR_MAGENTA, -1)
    curses.init_pair(colors["shadow"], curses.COLOR_BLACK, curses.COLOR_BLACK)
    return colors


def addstr(win, y, x, text, attr=0):
    try:
        win.addstr(y, x, text, attr)
    except curses.error:
        pass


def addch(win, y, x, char, attr=0):
    try:
        win.addch(y, x, char, attr)
    except curses.error:
        pass


def draw_center(win, y, text, width, attr=0):
    addstr(win, y, max(1, (width - len(text)) // 2), text, attr)


def spawn_food(snake):
    while True:
        food = [random.randint(5, BOX_H - 3), random.randint(2, BOX_W - 3)]
        if food not in snake:
            return food


def draw_too_small(stdscr, height, width):
    stdscr.erase()
    message = f"Terminal too small: need {BOX_W + 6}x{BOX_H + 4}"
    addstr(stdscr, height // 2, max(0, (width - len(message)) // 2), message)
    addstr(stdscr, height // 2 + 1, max(0, (width - 17) // 2), "Press q to quit")
    stdscr.refresh()


def draw_frame(win, score, colors):
    border = curses.color_pair(colors["border"]) | curses.A_BOLD
    title = curses.color_pair(colors["title"]) | curses.A_BOLD
    muted = curses.color_pair(colors["muted"])
    score_style = curses.color_pair(colors["score"]) | curses.A_BOLD

    win.erase()
    win.attron(border)
    win.box()
    win.attroff(border)

    draw_center(win, 0, " SNAKE ", BOX_W, title)
    addstr(win, 1, 2, "┌" + "─" * (BOX_W - 6) + "┐", muted)
    addstr(win, 2, 2, "│", muted)
    draw_center(win, 2, "eat the fruit, dodge yourself", BOX_W, muted)
    addstr(win, 2, BOX_W - 3, "│", muted)
    addstr(win, 3, 2, "└" + "─" * (BOX_W - 6) + "┘", muted)
    addstr(win, 1, BOX_W - 13, f"Score {score:03}", score_style)

    for y in range(5, BOX_H - 2):
        for x in range(2, BOX_W - 2):
            if (x + y) % 6 == 0:
                addch(win, y, x, ".", muted | curses.A_DIM)

    addstr(win, BOX_H - 2, 2, "↑ ↓ ← → move", muted)
    addstr(win, BOX_H - 2, BOX_W - 13, "q quit", muted)


def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(TICK_MS)
    colors = init_colors()

    sh, sw = stdscr.getmaxyx()
    if sh < BOX_H + 4 or sw < BOX_W + 6:
        while True:
            draw_too_small(stdscr, sh, sw)
            if stdscr.getch() == ord("q"):
                return
            time.sleep(0.1)

    top = (sh - BOX_H) // 2
    left = (sw - BOX_W) // 2

    shadow = curses.newwin(BOX_H, BOX_W, top + 1, left + 2)
    shadow.bkgd(" ", curses.color_pair(colors["shadow"]) | curses.A_DIM)

    win = curses.newwin(BOX_H, BOX_W, top, left)
    win.keypad(True)
    win.timeout(TICK_MS)

    snake = [[BOX_H // 2, BOX_W // 4 + i] for i in range(4)]
    direction = curses.KEY_RIGHT
    food = spawn_food(snake)
    score = 0

    while True:
        shadow.erase()
        shadow.refresh()
        draw_frame(win, score, colors)

        addch(
            win,
            food[0],
            food[1],
            "◆",
            curses.color_pair(colors["food"]) | curses.A_BOLD,
        )

        for index, (y, x) in enumerate(snake):
            if index == len(snake) - 1:
                char = {
                    curses.KEY_RIGHT: "▶",
                    curses.KEY_LEFT: "◀",
                    curses.KEY_UP: "▲",
                    curses.KEY_DOWN: "▼",
                }[direction]
                addch(win, y, x, char, curses.color_pair(colors["head"]) | curses.A_BOLD)
            else:
                addch(win, y, x, "●", curses.color_pair(colors["snake"]) | curses.A_BOLD)

        win.refresh()

        key = win.getch()
        if key == ord("q"):
            break
        if key in [curses.KEY_RIGHT, curses.KEY_LEFT, curses.KEY_UP, curses.KEY_DOWN]:
            opposite = {
                curses.KEY_RIGHT: curses.KEY_LEFT,
                curses.KEY_LEFT: curses.KEY_RIGHT,
                curses.KEY_UP: curses.KEY_DOWN,
                curses.KEY_DOWN: curses.KEY_UP,
            }
            if key != opposite[direction]:
                direction = key

        head = snake[-1][:]
        if direction == curses.KEY_RIGHT:
            head[1] += 1
        elif direction == curses.KEY_LEFT:
            head[1] -= 1
        elif direction == curses.KEY_UP:
            head[0] -= 1
        elif direction == curses.KEY_DOWN:
            head[0] += 1

        if head[0] <= 4:
            head[0] = BOX_H - 3
        if head[0] >= BOX_H - 2:
            head[0] = 5
        if head[1] <= 1:
            head[1] = BOX_W - 3
        if head[1] >= BOX_W - 2:
            head[1] = 2

        snake.append(head)
        if head == food:
            score += 10
            food = spawn_food(snake)
        else:
            snake.pop(0)


curses.wrapper(main)
