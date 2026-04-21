import curses
import time

def main(stdscr):
    # Setup
    curses.curs_set(0)  # Hide cursor
    stdscr.nodelay(True)  # Non-blocking input
    stdscr.timeout(150)  # Refresh rate in ms

    # Game area
    sh, sw = stdscr.getmaxyx()
    box_h, box_w = 20, 40
    top = (sh - box_h) // 2
    left = (sw - box_w) // 2

    # Draw border
    win = curses.newwin(box_h, box_w, top, left)
    win.keypad(True)
    win.timeout(150)
    win.border()

    # Snake starts in the middle, moving right
    snake = [[box_h // 2, box_w // 4 + i] for i in range(3)]
    direction = curses.KEY_RIGHT

    while True:
        win.clear()
        win.border()

        # Draw snake
        for y, x in snake:
            try:
                win.addch(y, x, curses.ACS_BLOCK)
            except curses.error:
                pass

        win.refresh()

        # Move snake
        head = snake[-1][:]
        if direction == curses.KEY_RIGHT:
            head[1] += 1
        elif direction == curses.KEY_LEFT:
            head[1] -= 1
        elif direction == curses.KEY_UP:
            head[0] -= 1
        elif direction == curses.KEY_DOWN:
            head[0] += 1

        snake.append(head)
        snake.pop(0)  # Remove tail (no growth yet)

        # Wrap around borders
        if head[0] <= 0: head[0] = box_h - 2
        if head[0] >= box_h - 1: head[0] = 1
        if head[1] <= 0: head[1] = box_w - 2
        if head[1] >= box_w - 1: head[1] = 1

        # Handle input
        key = win.getch()
        if key == ord('q'):
            break
        # Prevent reversing into yourself
        if key in [curses.KEY_RIGHT, curses.KEY_LEFT, curses.KEY_UP, curses.KEY_DOWN]:
            opposite = {
                curses.KEY_RIGHT: curses.KEY_LEFT,
                curses.KEY_LEFT: curses.KEY_RIGHT,
                curses.KEY_UP: curses.KEY_DOWN,
                curses.KEY_DOWN: curses.KEY_UP,
            }
            if key != opposite[direction]:
                direction = key

curses.wrapper(main)
