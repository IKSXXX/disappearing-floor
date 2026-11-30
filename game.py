import tkinter as tk
from tkinter import messagebox
from time import perf_counter


# S — старт, E — выход, . — пол, # — пустое место.
LEVELS = [
    ["S..", "...", "..E"],
    ["S..##", ".....", ".#...", "...#E"],
    ["S.#..#", ".....#", ".#...#", "......", "#....E"],
    ["S.#....", "..#....", ".......", "#......", "###...E"],
    ["S...###", ".......", ".#...#.", "..##...", "......#", "......E"],
]
# Стрелки меняют строку или столбец на одну клетку.
MOVES = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
SIZE = 48
WIDTH = 7 * SIZE + 32
HEIGHT = 6 * SIZE + 32
BACKGROUND = "#eef3f8"


def draw():
    """Рисуем оставшиеся клетки, игрока и выход."""
    board.delete("all")
    layout = LEVELS[level]
    # Подбираем отступы, чтобы поле было по центру окна.
    left = (WIDTH - len(layout[0]) * SIZE) // 2
    top = (HEIGHT - len(layout) * SIZE) // 2

    for cell in cells:
        row, col = cell
        x = left + col * SIZE
        y = top + row * SIZE
        color = "#edf2f8"
        if cell == player:
            color = "#4b85e8"
        elif cells[cell] == "E":
            color = "#69c994"
        board.create_rectangle(x + 1, y + 1, x + SIZE - 1, y + SIZE - 1,
                               fill=color, outline="#98a8bd")


def update_info():
    """Обновляем счётчик клеток, таймер и рекорд."""
    # Когда таймер остановлен, показываем время последней попытки.
    time = seconds
    if started_at is not None:
        time = perf_counter() - started_at
    record = "—"
    if records[level] is not None:
        record = f"{records[level]:.3f} с"
    # Клетку под игроком тоже считаем пройденной.
    visited = total - len(cells) + 1
    info["text"] = (f"Уровень {level + 1}/{len(LEVELS)}    Клетки {visited}/{total}\n"
                    f"Время {time:.3f} с    Рекорд {record}")
    # Tkinter снова вызовет эту функцию через 50 мс.
    window.after(50, update_info)


def start_level(event=None):
    """Загружаем карту и ставим игрока на старт."""
    global cells, player, total, seconds, started_at

    # Ключ словаря — пара (строка, столбец), значение — символ на карте.
    cells = {}
    for row, line in enumerate(LEVELS[level]):
        for col, tile in enumerate(line):
            if tile != "#":
                cells[row, col] = tile
            if tile == "S":
                player = (row, col)

    total = len(cells)
    seconds = 0
    # На первом уровне таймер ждёт первого хода.
    started_at = None if level == 0 else perf_counter()
    status["text"] = "Стрелками пройди все клетки до выхода."
    back_button["state"] = "disabled" if level == 0 else "normal"
    next_button.config(text="Следующий уровень (Enter)", state="disabled")
    draw()


def move(event):
    """Делаем ход по стрелке и проверяем, закончилась ли попытка."""
    global player, seconds, started_at

    if cells[player] == "E":
        return
    row, col = player
    dr, dc = MOVES[event.keysym]
    row += dr
    col += dc
    # В словаре нет пустых и провалившихся клеток.
    if (row, col) not in cells:
        return

    if started_at is None:
        started_at = perf_counter()
    # Убираем клетку, с которой ушёл игрок.
    del cells[player]
    player = (row, col)
    draw()

    # Пока рядом есть клетка и игрок не на выходе, ходить можно дальше.
    at_exit = cells[player] == "E"
    if not at_exit:
        for dr, dc in MOVES.values():
            if (row + dr, col + dc) in cells:
                return

    # Если дошли до выхода или зашли в тупик, останавливаем таймер.
    seconds = round(perf_counter() - started_at, 3)
    started_at = None
    if not at_exit:
        status["text"] = "Тупик. Попробуй ещё раз."
    elif len(cells) > 1:
        status["text"] = "Ты добрался до выхода слишком рано."
    else:
        status["text"] = "Уровень пройден!"
        if level == len(LEVELS) - 1:
            status["text"] = "Все уровни пройдены!"
            next_button["text"] = "К первому уровню (Enter)"
        next_button["state"] = "normal"

        # Первый результат записываем, а при улучшении показываем окно.
        old_record = records[level]
        if old_record is None or seconds < old_record:
            records[level] = seconds
            if old_record is not None:
                messagebox.showinfo("Новый рекорд!",
                                    f"Было: {old_record:.3f} с\nСтало: {seconds:.3f} с",
                                    parent=window)


def previous_level():
    """Открываем предыдущий уровень с начала."""
    global level
    level -= 1
    start_level()


def next_level(event=None):
    """После победы открываем следующий уровень или возвращаемся к первому."""
    global level
    if next_button["state"] == "normal":
        # После последнего уровня остаток от деления даёт 0.
        level = (level + 1) % len(LEVELS)
        start_level()


if __name__ == "__main__":
    # Создаём окно, поле, надписи и кнопки.
    window = tk.Tk()
    window.title("Исчезающий пол")
    window.configure(bg=BACKGROUND)
    window.resizable(False, False)

    info = tk.Label(window, bg=BACKGROUND, font=("Arial", 10))
    info.pack(pady=(12, 8))
    board = tk.Canvas(window, width=WIDTH, height=HEIGHT, bg="#26354b", highlightthickness=0)
    board.pack(padx=16)
    status = tk.Label(window, bg=BACKGROUND)
    status.pack(pady=8)

    buttons = tk.Frame(window, bg=BACKGROUND)
    buttons.pack(pady=(0, 12))
    back_button = tk.Button(buttons, text="Назад", command=previous_level)
    back_button.pack(side="left", padx=4)
    tk.Button(buttons, text="Заново (Esc)", command=start_level).pack(side="left", padx=4)
    next_button = tk.Button(buttons, command=next_level)
    next_button.pack(side="left", padx=4)

    # Начинаем с первого уровня. None означает, что рекорда пока нет.
    level = 0
    records = [None] * len(LEVELS)
    start_level()
    update_info()

    # Связываем клавиши с ходом, перезапуском и переходом.
    for key in MOVES:
        window.bind(f"<{key}>", move)
    window.bind("<Escape>", start_level)
    window.bind("<Return>", next_level)
    window.bind("<KP_Enter>", next_level)
    window.mainloop()