"""Read and validate the game's JSON configuration."""

import json
import logging
from dataclasses import dataclass
from pathlib import Path

LOGGER = logging.getLogger(__name__)
MIN_DIMENSION = 3
MAX_DIMENSION = 256


class ConfigError(ValueError):
    """Indicate that the configuration file could not be loaded."""


@dataclass(frozen=True)
class LevelConfig:
    """Store the width and height of a maze in cells."""

    width: int = 15
    height: int = 15


@dataclass(frozen=True)
class GameConfig:
    """Store the validated settings used by the game."""

    level: tuple[LevelConfig, ...] = (LevelConfig(),)
    highscore_filename: str = "highscores.json"
    lives: int = 3
    pacgum: int = 42
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    seed: int = 42
    level_max_time: int = 90


def _read_integer(
    settings: dict[str, object],
    key: str,
    default: int,
    minimum: int,
    maximum: int | None = None,
    prefix: str = "",
) -> int:
    """Return an integer in the accepted range, or warn and use the default."""
    value = settings.get(key)
    if type(value) is int and value >= minimum:
        if maximum is None or value <= maximum:
            return value

    expected = f"an integer >= {minimum}"
    if maximum is not None:
        expected = f"an integer between {minimum} and {maximum}"
    reason = "missing" if key not in settings else f"expected {expected}"
    LOGGER.warning("%s%s: %s. Using %d.", prefix, key, reason, default)
    return default


def _read_levels(settings: dict[str, object]) -> tuple[LevelConfig, ...]:
    """Validate each level and preserve the order from the configuration."""
    default = LevelConfig()
    entries = settings.get("level")
    if not isinstance(entries, list) or not entries:
        reason = "missing" if "level" not in settings else (
            "expected a nonempty array"
        )
        LOGGER.warning(
            "level: %s. Using one %dx%d level.",
            reason, default.width, default.height,
        )
        return (default,)

    levels: list[LevelConfig] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            LOGGER.warning(
                "level[%d]: expected an object. Using %dx%d.",
                index, default.width, default.height,
            )
            levels.append(default)
            continue

        prefix = f"level[{index}]."
        width = _read_integer(
            entry, "width", default.width, MIN_DIMENSION, MAX_DIMENSION,
            prefix,
        )
        height = _read_integer(
            entry, "height", default.height, MIN_DIMENSION, MAX_DIMENSION,
            prefix,
        )
        levels.append(LevelConfig(width, height))
    return tuple(levels)


def _read_highscore_filename(settings: dict[str, object], default: str) -> str:
    """Return a nonempty filename, or warn and use the default."""
    key = "highscore_filename"
    value = settings.get(key)
    if isinstance(value, str) and value.strip() and "\0" not in value:
        return value
    reason = "missing" if key not in settings else "expected a nonempty string"
    LOGGER.warning("%s: %s. Using %r.", key, reason, default)
    return default


def _reject_json_constant(value: str) -> None:
    """Reject nonstandard numeric constants accepted by Python's decoder."""
    raise ValueError(f"{value} is not valid JSON")


def load_config(filename: str | Path) -> GameConfig:
    """Load settings, raising ConfigError if the file or JSON is unreadable."""
    path = Path(filename)
    try:
        with path.open(encoding="utf-8-sig") as config_file:
            # Keep comment lines as newlines for JSON error locations.
            source = "".join(
                "\n" if line.lstrip().startswith("#") else line
                for line in config_file
            )
    except (OSError, ValueError) as error:
        raise ConfigError(f"Cannot read {path!s}: {error}") from error

    try:
        settings = json.loads(source, parse_constant=_reject_json_constant)
    except (ValueError, RecursionError) as error:
        raise ConfigError(f"Invalid JSON in {path!s}: {error}") from error
    if not isinstance(settings, dict):
        raise ConfigError(f"{path!s}: expected a JSON object at the root")

    default = GameConfig()
    return GameConfig(
        level=_read_levels(settings),
        highscore_filename=_read_highscore_filename(
            settings, default.highscore_filename,
        ),
        lives=_read_integer(settings, "lives", default.lives, 1),
        pacgum=_read_integer(settings, "pacgum", default.pacgum, 1),
        points_per_pacgum=_read_integer(
            settings, "points_per_pacgum", default.points_per_pacgum, 0,
        ),
        points_per_super_pacgum=_read_integer(
            settings, "points_per_super_pacgum",
            default.points_per_super_pacgum, 0,
        ),
        points_per_ghost=_read_integer(
            settings, "points_per_ghost", default.points_per_ghost, 0,
        ),
        seed=_read_integer(settings, "seed", default.seed, 1),
        level_max_time=_read_integer(
            settings, "level_max_time", default.level_max_time, 1,
        ),
    )
