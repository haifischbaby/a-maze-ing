from __future__ import annotations
from collections import deque

import random

N, E, S, W = 1, 2, 4, 8
ALL_WALLS = N | E | S | W

_MOVES: tuple[tuple[int, int, int, int], ...] = (
    (0, -1, N, S),
    (1, 0, E, W),
    (0, 1, S, N),
    (-1, 0, W, E),
)

_LETTERS = {N: "N", E: "E", S: "S", W: "W"}

Cell = tuple[int, int]

_42_PATTERN: tuple[str, ...] = (
    "X.X.XXX",
    "X.X...X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
)
_PATTERN_W = len(_42_PATTERN[0])
_PATTERN_H = len(_42_PATTERN)


class MazeGenerator:
    """Placeholder. Replace with the real implementation from your partner."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool,
        seed: int | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.seed = seed
        self._rng = random.Random(seed)
        self._grid: list[list[int]] = [
            [ALL_WALLS for _ in range(width)] for _ in range(height)
        ]
        self._pattern: set[tuple[int,int]] = set()

        self._place_pattern()
        self._carve_path()


    @property
    def grid(self) -> list[list[int]]:
        return self._grid

    def solve(self) -> str:
        previous: dict[Cell, tuple[Cell, str] | None] = {self.entry: None}
        queue = deque([self.entry])
        while queue:
            x, y = queue.popleft()
            if (x, y) == self.exit:
                break
            for dx, dy, bit, _ in _MOVES:
                nxt = (x + dx, y + dy)
                if self._grid[y][x] & bit or nxt in previous:
                    continue
                if not (0 <= nxt[0] < self.width
                        and 0 <= nxt[1] < self.height):
                    continue
                previous[nxt] = ((x, y), _LETTERS[bit])
                queue.append(nxt)
        if self.exit not in previous:
            return ""
        letters: list[str] = []
        step = previous[self.exit]
        while step is not None:
            cell, letter = step
            letters.append(letter)
            step = previous[cell]
        return "".join(reversed(letters))

    @property
    def pattern_coords(self) -> set[tuple[int, int]]:
        return set(self._pattern)


    def _place_pattern(self) -> None:
        if self.width < _PATTERN_W + 2 or self.height < _PATTERN_H + 2:
            return
        x0 = (self.width - _PATTERN_W) // 2
        y0 = (self.height - _PATTERN_H) // 2

        coords = {
            (x0 + xn, y0 + yn)
            for yn, row in enumerate(_42_PATTERN)
            for xn, char in enumerate(row)
            if char == "X"
        }
        if self.entry in coords or self.exit in coords:
            return
        self._pattern = coords

    def _carve_path(self) -> None:
        visited = set(self._pattern)
        visited.add(self.entry)
        stack = [self.entry]

        while stack:
            x, y = stack[-1]
            options = []
            for dx, dy, mine, theirs in _MOVES:
                nx, ny = x + dx, y + dy
                if (0 <= nx < self.width
                    and 0 <= ny < self.height
                    and (nx, ny) not in visited):
                    options.append((nx, ny, mine, theirs))
            if not options:
                stack.pop()
                continue
            nx, ny, mine, theirs = self._rng.choice(options)
            self._grid[y][x] &= ~mine
            self._grid[ny][nx] &= ~theirs
            visited.add((nx, ny))
            stack.append((nx, ny))

