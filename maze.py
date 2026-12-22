"""Adapt the assigned maze generator to the game's level settings."""

from dataclasses import dataclass
from enum import Enum

from config_parser import GameConfig


Position = tuple[int, int]


class Direction(Enum):
    """Store the column and row offsets and matching wall masks."""

    NORTH = (0, -1, 1, 4)
    EAST = (1, 0, 2, 8)
    SOUTH = (0, 1, 4, 1)
    WEST = (-1, 0, 8, 2)


class MazeError(RuntimeError):
    """Indicate that the maze for a level could not be generated."""


@dataclass(frozen=True)
class Maze:
    """Store walls as walls[y][x], using N=1, E=2, S=4 and W=8."""

    walls: tuple[tuple[int, ...], ...]

    @property
    def width(self) -> int:
        """Return the number of columns."""
        return len(self.walls[0])

    @property
    def height(self) -> int:
        """Return the number of rows."""
        return len(self.walls)

    def step(self, position: Position, direction: Direction) -> Position:
        """Take one step from a valid cell, or stay when passage is blocked."""
        x, y = position
        dx, dy, outgoing_wall, incoming_wall = direction.value
        next_x, next_y = x + dx, y + dy
        if (
            0 <= next_x < self.width
            and 0 <= next_y < self.height
            and not self.walls[y][x] & outgoing_wall
            and not self.walls[next_y][next_x] & incoming_wall
        ):
            return next_x, next_y
        return position


def generate_maze(config: GameConfig, level_index: int) -> Maze:
    """Generate the maze for the given zero-based level index."""
    if not 0 <= level_index < len(config.level):
        raise MazeError(f"Invalid level index {level_index}")

    try:
        from mazegenerator import MazeGenerator
    except ImportError as error:
        message = "Cannot load mazegenerator. Run make install."
        raise MazeError(message) from error

    level = config.level[level_index]
    seed = config.seed if level_index == 0 else 0
    label = f"Level {level_index + 1} ({level.width}x{level.height})"
    try:
        generator = MazeGenerator(
            size=(level.width, level.height), perfect=False, seed=seed,
        )
        walls = tuple(tuple(row) for row in generator.maze)
        has_path = generator.shortest_path is not False
    except Exception as error:
        raise MazeError(f"{label}: maze generation failed: {error}") from error

    if len(walls) != level.height or any(
        len(row) != level.width for row in walls
    ):
        raise MazeError(f"{label}: generator returned incorrect dimensions")
    if any(
        type(cell) is not int or not 0 <= cell <= 15
        for row in walls for cell in row
    ):
        raise MazeError(f"{label}: generator returned invalid wall values")
    if not has_path:
        raise MazeError(f"{label}: no path between the maze entry and exit")

    return Maze(walls)
