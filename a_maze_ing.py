"""A-Maze-ing — main entry point."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable
from config_parser import ConfigError, load_config
from mazegen.generator import MazeGenerator
import render

RED = "\033[31m"
GREEN = "\033[32m"
BLUE = "\033[34m"
MAGENTA = "\033[36m"
RESET = "\033[0m"

def write_output(path: Path, generator: MazeGenerator) -> None:
    lines = [
        "".join(f"{cell:X}" for cell in row)
        for row in generator.grid
    ]
    lines.append("")
    lines.append(f"{GREEN}{generator.entry[0]},{generator.entry[1]}{RESET}"
                 f"         # entry  (x, y)")
    lines.append(f"{RED}{generator.exit[0]},{generator.exit[1]}{RESET}"
                 f"         # exit  (x, y)")
    lines.append(f"{MAGENTA}{generator.solve()}{RESET}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def grid_to_hex(grid: list[list[int]]) -> list[str]:
    return ["".join(f"{cell:X}" for cell in row) for row in grid]


def make_generate(first: MazeGenerator) -> Callable[[], list[str]]:
    pending: list[MazeGenerator] = [first]

    def generate() -> list[str]:
        if pending:
            maze = pending.pop()
        else:
            maze = MazeGenerator(
                first.width, first.height, first.entry,
                first.exit, first.perfect,
            )
        return grid_to_hex(maze.grid)

    return generate


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"Usage: {argv[0]} config.txt", file=sys.stderr)
        return 2

    config_path = Path(argv[1])
    try:
        config = load_config(config_path)
    except ConfigError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    generator = MazeGenerator(
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit=config.exit,
        perfect=config.perfect,
        seed=config.seed
    )


    print(f"  pattern  : {sorted(generator.pattern_coords)}")
    try:
        if not generator.pattern_coords:
            raise OSError
        write_output(config.output_file, generator)
    except OSError as e:
        print(f"Error: cannot write {config.output_file}: {e}",
              file=sys.stderr)
        return 1
    print("Configuration loaded successfully:")
    print(f"  size     : {config.width}x{config.height}")
    print(f"  entry    : {config.entry}")
    print(f"  exit     : {config.exit}")
    print(f"  perfect  : {config.perfect}")
    print(f"  output   : {config.output_file}")

    render.run_interactive(make_generate(generator), generator.entry, generator.exit)
    print(f"  pattern  : {sorted(generator.pattern_coords)}")
    return 0




if __name__ == "__main__":
    sys.exit(main(sys.argv))


    # for y, row in enumerate(generator.grid):
    #     cells = []
    #     for x, cell in enumerate(row):
    #         text = f"{cell:X}"
    #         if (x, y) == generator.entry:
    #             text = f"{GREEN}{text}{RESET}"
    #         if (x, y) == generator.exit:
    #             text = f"{RED}{text}{RESET}"
    #         elif (x, y) in generator.pattern_coords:
    #             text = f"{BLUE}{text}{RESET}"
    #         cells.append(text)
    #     print(" ".join(cells))