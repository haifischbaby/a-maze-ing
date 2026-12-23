import random
from collections import deque
from typing import Callable
from mazegen.generator import MazeGenerator

Cell = tuple[int, int]

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
DIRECTIONS = [(0, -1, NORTH), (1, 0, EAST), (0, 1, SOUTH), (-1, 0, WEST)]

COLORS: list[tuple[str, int]] = [
    ("white", 47),
    ("blue", 44),
    ("magenta", 45),
    ("cyan", 46),
    ("grey", 100),
]
ENTRY_CODE = 42
EXIT_CODE = 41
PATH_CODE = 43
OPEN = "  "


def tile(code: int) -> str:
    return f"\033[{code}m  \033[0m"


def find_path(grid: list[str], entry: Cell, exit_: Cell) -> list[Cell]:
    height, width = len(grid), len(grid[0])
    previous: dict[Cell, Cell | None] = {entry: None}
    queue = deque([entry])
    while queue:
        cell = queue.popleft()
        if cell == exit_:
            break
        x, y = cell
        value = int(grid[y][x], 16)
        for dx, dy, bit in DIRECTIONS:
            nxt = (x + dx, y + dy)
            if value & bit or nxt in previous:
                continue
            if not (0 <= nxt[0] < width and 0 <= nxt[1] < height):
                continue
            previous[nxt] = cell
            queue.append(nxt)
    if exit_ not in previous:
        return []
    path: list[Cell] = []
    node: Cell | None = exit_
    while node is not None:
        path.append(node)
        node = previous[node]
    path.reverse()
    return path


def _touching(r: int, c: int, width: int, height: int) -> list[Cell]:
    ys = [r // 2 - 1, r // 2] if r % 2 == 0 else [(r - 1) // 2]
    xs = [c // 2 - 1, c // 2] if c % 2 == 0 else [(c - 1) // 2]
    return [
        (x, y)
        for y in ys
        for x in xs
        if 0 <= x < width and 0 <= y < height
    ]


def render_maze(
    grid: list[str],
    entry: Cell,
    exit_: Cell,
    path: list[Cell],
    wall_code: int,
    pattern_code: int,
) -> str:
    height, width = len(grid), len(grid[0])
    wall = tile(wall_code)
    canvas = [[wall] * (2 * width + 1) for _ in range(2 * height + 1)]
    closed = {
        (x, y)
        for y, row in enumerate(grid)
        for x, char in enumerate(row)
        if int(char, 16) == 15
    }

    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            if (x, y) in closed:
                continue
            value = int(char, 16)
            cy, cx = 2 * y + 1, 2 * x + 1
            canvas[cy][cx] = OPEN
            if not value & NORTH:
                canvas[cy - 1][cx] = OPEN
            if not value & EAST:
                canvas[cy][cx + 1] = OPEN
            if not value & SOUTH:
                canvas[cy + 1][cx] = OPEN
            if not value & WEST:
                canvas[cy][cx - 1] = OPEN

    pattern = tile(pattern_code)
    for r in range(2 * height + 1):
        for c in range(2 * width + 1):
            cells = _touching(r, c, width, height)
            if cells and all(cell in closed for cell in cells):
                canvas[r][c] = pattern

    mark = tile(PATH_CODE)
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        canvas[2 * y1 + 1][2 * x1 + 1] = mark
        canvas[y1 + y2 + 1][x1 + x2 + 1] = mark
    if path:
        canvas[2 * path[-1][1] + 1][2 * path[-1][0] + 1] = mark

    canvas[2 * entry[1] + 1][2 * entry[0] + 1] = tile(ENTRY_CODE)
    canvas[2 * exit_[1] + 1][2 * exit_[0] + 1] = tile(EXIT_CODE)
    return "\n".join("".join(line) for line in canvas)


def run_interactive(
    generate: Callable[[], list[str]],
    entry: Cell,
    exit_: Cell,
) -> None:
    grid = generate()
    show_path = False
    wall_index = 0
    pattern_index = 3

    while True:
        path = find_path(grid, entry, exit_) if show_path else []
        print("\033[H\033[2J", end="")
        print(render_maze(grid, entry, exit_, path,
            COLORS[wall_index][1], COLORS[pattern_index][1],
        ))
        print()
        print(
            f"{tile(ENTRY_CODE)} entry  {tile(EXIT_CODE)} exit  "
            f"{tile(PATH_CODE)} shortest path"
        )
        print(
            f"Walls: {COLORS[wall_index][0]} | "
            f"42 pattern: {COLORS[pattern_index][0]} | "
            f"Path: {'shown' if show_path else 'hidden'}"
        )
        print("1. Re-generate a new maze")
        print("2. Show/Hide shortest path")
        print("3. Change wall colour")
        print("4. Change 42 pattern colour")
        print("5. Quit")
        try:
            choice = input("Choice: ").strip()
        except EOFError:
            break
        if choice == "1":
            grid = generate()
        elif choice == "2":
            show_path = not show_path
        elif choice == "3":
            wall_index = (wall_index + 1) % len(COLORS)
        elif choice == "4":
            pattern_index = (pattern_index + 1) % len(COLORS)
        elif choice == "5":
            break


DIGITS = {
    "4": ["X.X", "X.X", "XXX", "..X", "..X"],
    "2": ["XXX", "..X", "XXX", "X..", "XXX"],
}