import tkinter as tk


# S — старт, E — выход, . — клетка, # — пустое место.
LEVELS = [
    ["S..", "...", "..E"],
    ["S..##", ".....", ".#...", "...#E"],
    ["S.#..#", ".....#", ".#...#", "......", "#....E"],
]
MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
SIZE = 48
BOARD_WIDTH = 320
BOARD_HEIGHT = 272


def draw():
    board.delete("all")
    layout = LEVELS[level]
    left = (BOARD_WIDTH - len(layout[0]) * SIZE) // 2
    top = (BOARD_HEIGHT - len(layout) * SIZE) // 2

    for row, col in floor:
        x, y = left + col * SIZE, top + row * SIZE
        color = "white"
        if (row, col) == player:
            color = "cornflowerblue"
        elif (row, col) == exit_cell:
            color = "lightgreen"
        board.create_rectangle(x + 1, y + 1, x + SIZE - 1, y + SIZE - 1,
                               fill=color, outline="gray55")


def start_level():
    global floor, player, exit_cell, finished
    layout = LEVELS[level]
    floor = set()
    for row, line in enumerate(layout):
        for col, tile in enumerate(line):
            if tile != "#":
                floor.add((row, col))
            if tile == "S":
                player = (row, col)
            elif tile == "E":
                exit_cell = (row, col)

    finished = False
    status.config(text=f"Уровень {level + 1}. Ходи стрелками.")
    next_button.config(state="disabled")
    draw()


def move(event):
    global player, finished
    if event.keysym == "Escape":
        start_level()
        return
    if event.keysym in ("Return", "KP_Enter"):
        next_button.invoke()
        return
    if finished or event.keysym not in MOVES:
        return

    row, col = player
    dr, dc = MOVES[event.keysym]
    new_cell = (row + dr, col + dc)
    if new_cell not in floor:
        return

    floor.remove(player)
    player = new_cell
    draw()

    if player == exit_cell:
        finished = True
        if len(floor) > 1:
            status.config(text="Ты добрался до выхода слишком рано.")
        elif level == len(LEVELS) - 1:
            status.config(text="Все уровни пройдены!")
        else:
            status.config(text="Уровень пройден!")
            next_button.config(state="normal")
        return

    row, col = player
    for dr, dc in MOVES.values():
        if (row + dr, col + dc) in floor:
            return
    finished = True
    status.config(text="Тупик. Попробуй ещё раз.")


def next_level():
    global level
    level += 1
    start_level()


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Исчезающий пол")
    window.resizable(False, False)
    status = tk.Label(window)
    status.pack(pady=(12, 8))
    board = tk.Canvas(window, width=BOARD_WIDTH, height=BOARD_HEIGHT,
                      bg="gray25", highlightthickness=0)
    board.pack(padx=16)
    buttons = tk.Frame(window)
    buttons.pack(pady=(10, 12))
    tk.Button(buttons, text="Заново (Esc)", command=start_level).pack(side="left", padx=4)
    next_button = tk.Button(buttons, text="Следующий уровень (Enter)", command=next_level)
    next_button.pack(side="left", padx=4)

    level = 0
    start_level()
    window.bind("<KeyPress>", move)
    window.mainloop()
