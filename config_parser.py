# from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class ConfigError(Exception):
    """Raised when the configuration file is invalid."""


@dataclass(frozen=True)
class MazeConfig:
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: Path
    perfect: bool
    seed: int | None


_MANDATORY_KEYS = {
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
}


def _parse_int(value: str, key: str) -> int:
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigError(f"{key}: expected integer, got {value!r}") from exc


def _parse_coords(value: str, key: str) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(
            f"{key}: expected 'x,y' format, got {value!r}"
        )
    x_str, y_str = (p.strip() for p in parts)
    x = _parse_int(x_str, f"{key}.x")
    y = _parse_int(y_str, f"{key}.y")
    return (x, y)


def _parse_bool(value: str, key: str) -> bool:
    lowered = value.strip().lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ConfigError(
        f"{key}: expected 'True' or 'False', got {value!r}"
    )


def _read_raw(path: Path) -> dict[str, str]:
    """Read the file into a {KEY: raw_value} dict, skipping comments/empties."""
    if not path.exists():
        raise ConfigError(f"config file not found: {path}")
    if not path.is_file():
        raise ConfigError(f"config path is not a file: {path}")

    entries: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"cannot read {path}: {exc}") from exc

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigError(
                f"line {lineno}: expected 'KEY=VALUE', got {line!r}"
            )
        key, _, value = line.partition("=")
        key = key.strip().upper()
        value = value.strip()
        if not key:
            raise ConfigError(f"line {lineno}: empty key")
        if key in entries:
            raise ConfigError(f"line {lineno}: duplicate key {key!r}")
        entries[key] = value

    return entries


def load_config(path: str | Path) -> MazeConfig:
    """Parse, validate and return a :class:`MazeConfig`.

    Raises:
        ConfigError: if the file is missing, malformed, or any value is
            out of range.
    """
    path = Path(path)
    raw = _read_raw(path)

    missing = _MANDATORY_KEYS - raw.keys()
    if missing:
        raise ConfigError(
            "missing mandatory key(s): " + ", ".join(sorted(missing))
        )
    
    width = _parse_int(raw["WIDTH"], "WIDTH")
    height = _parse_int(raw["HEIGHT"], "HEIGHT")
    if width <= 0:
        raise ConfigError(f"WIDTH must be > 0, got {width}")
    if height <= 0:
        raise ConfigError(f"HEIGHT must be > 0, got {height}")

    entry = _parse_coords(raw["ENTRY"], "ENTRY")
    exit_ = _parse_coords(raw["EXIT"], "EXIT")

    seed = None
    if "SEED" in raw:
        seed = _parse_int(raw["SEED"], "SEED")
    for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_)):
        if not (0 <= x < width):
            raise ConfigError(
                f"{name}.x={x} out of bounds [0, {width - 1}]"
            )
        if not (0 <= y < height):
            raise ConfigError(
                f"{name}.y={y} out of bounds [0, {height - 1}]"
            )

    if entry == exit_:
        raise ConfigError(
            f"ENTRY and EXIT must differ, both are {entry}"
        )

    output_file = Path(raw["OUTPUT_FILE"])
    if not raw["OUTPUT_FILE"]:
        raise ConfigError("OUTPUT_FILE must not be empty")

    perfect = _parse_bool(raw["PERFECT"], "PERFECT")

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
    )