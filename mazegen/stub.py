# """Temporary stub matching the agreed MazeGenerator contract."""

# from __future__ import annotations


# class MazeGenerator:
#     """Placeholder. Replace with the real implementation from your partner."""

#     def __init__(
#         self,
#         width: int,
#         height: int,
#         entry: tuple[int, int],
#         exit: tuple[int, int],
#         perfect: bool,
#         seed: int | None = None,
#     ) -> None:
#         self.width = width
#         self.height = height
#         self.entry = entry
#         self.exit = exit
#         self.perfect = perfect
#         self.seed = seed
#         self._grid: list[list[int]] = [
#             [0 for _ in range(width)] for _ in range(height)
#         ]

#     @property
#     def grid(self) -> list[list[int]]:
#         return self._grid

#     def solve(self) -> str:
#         return ""

#     @property
#     def pattern_coords(self) -> set[tuple[int, int]]:
#         return set()