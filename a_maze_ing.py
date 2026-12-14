"""A-Maze-ing — main entry point."""

from __future__ import annotations

import sys
from pathlib import Path

from config_parser import ConfigError, load_config
from mazegen.generator import MazeGenerator


def write_output(path: Path, generator: MazeGenerator) -> None:
    lines = [
        "".join(f"{cell:X}" for cell in row)
        for row in generator.grid
    ]
    lines.append("")
    lines.append(f"{generator.entry[0]},{generator.entry[1]}")
    lines.append(f"{generator.exit[0]},{generator.exit[1]}")
    lines.append(generator.solve())
    print("test")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("test")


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

    RED = "\033[31m"
    GREEN = "\033[32m"
    BLUE = "\033[34m"
    RESET = "\033[0m"

    for y, row in enumerate(generator.grid):
        cells = []
        for x, cell in enumerate(row):
            text = f"{cell:X}"
            if (x, y) == generator.entry:
                text = f"{GREEN}{text}{RESET}"
            if (x, y) == generator.exit:
                text = f"{RED}{text}{RESET}"
            elif (x, y) in generator.pattern_coords:
                text = f"{BLUE}{text}{RESET}"
            cells.append(text)
        print(" ".join(cells))
    print(f"  pattern  : {sorted(generator.pattern_coords)}")
    try:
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
    for y, row in enumerate(generator.grid):
        cells = []
        for x, cell in enumerate(row):
            text = f"{cell:X}"
            if (x, y) == generator.entry:
                text = f"{GREEN}{text}{RESET}"
            if (x, y) == generator.exit:
                text = f"{RED}{text}{RESET}"
            elif (x, y) in generator.pattern_coords:
                text = f"{BLUE}{text}{RESET}"
            cells.append(text)
        print(" ".join(cells))
    print(f"  pattern  : {sorted(generator.pattern_coords)}")
    return 0




if __name__ == "__main__":
    sys.exit(main(sys.argv))