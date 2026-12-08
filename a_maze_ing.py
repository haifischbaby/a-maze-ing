"""A-Maze-ing — main entry point."""

from __future__ import annotations

import sys
from pathlib import Path

from config_parser import ConfigError, load_config
from mazegen.stub import MazeGenerator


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
    )

    print("Configuration loaded successfully:")
    print(f"  size     : {config.width}x{config.height}")
    print(f"  entry    : {config.entry}")
    print(f"  exit     : {config.exit}")
    print(f"  perfect  : {config.perfect}")
    print(f"  output   : {config.output_file}")
    print(f"  grid row0: {generator.grid[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))