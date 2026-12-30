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


