"""Unit tests for config_parser."""

from __future__ import annotations

from pathlib import Path

import pytest

from config_parser import ConfigError, load_config


def write(tmp_path: Path, content: str) -> Path:
    p = tmp_path / "config.txt"
    p.write_text(content, encoding="utf-8")
    return p


def test_loads_valid_config(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "WIDTH=20\nHEIGHT=15\nENTRY=0,0\nEXIT=19,14\n"
        "OUTPUT_FILE=maze.txt\nPERFECT=True\n",
    )
    cfg = load_config(path)
    assert cfg.width == 20 and cfg.height == 15
    assert cfg.entry == (0, 0) and cfg.exit == (19, 14)
    assert cfg.perfect is True
    assert cfg.output_file == Path("maze.txt")


def test_ignores_comments_and_blanks(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "# header\n\nWIDTH=3\nHEIGHT=3\nENTRY=0,0\nEXIT=2,2\n"
        "OUTPUT_FILE=o.txt\nPERFECT=False\n",
    )
    assert load_config(path).perfect is False


def test_missing_key(tmp_path: Path) -> None:
    path = write(tmp_path, "WIDTH=3\nHEIGHT=3\n")
    with pytest.raises(ConfigError, match="missing mandatory"):
        load_config(path)


def test_bad_int(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "WIDTH=abc\nHEIGHT=3\nENTRY=0,0\nEXIT=2,2\n"
        "OUTPUT_FILE=o.txt\nPERFECT=True\n",
    )
    with pytest.raises(ConfigError, match="WIDTH"):
        load_config(path)


def test_entry_out_of_bounds(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "WIDTH=3\nHEIGHT=3\nENTRY=5,5\nEXIT=2,2\n"
        "OUTPUT_FILE=o.txt\nPERFECT=True\n",
    )
    with pytest.raises(ConfigError, match="out of bounds"):
        load_config(path)


def test_entry_equals_exit(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "WIDTH=3\nHEIGHT=3\nENTRY=1,1\nEXIT=1,1\n"
        "OUTPUT_FILE=o.txt\nPERFECT=True\n",
    )
    with pytest.raises(ConfigError, match="must differ"):
        load_config(path)


def test_bad_bool(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        "WIDTH=3\nHEIGHT=3\nENTRY=0,0\nEXIT=2,2\n"
        "OUTPUT_FILE=o.txt\nPERFECT=maybe\n",
    )
    with pytest.raises(ConfigError, match="True"):
        load_config(path)


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_config(tmp_path / "nope.txt")