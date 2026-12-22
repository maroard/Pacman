"""Command-line entry point for the game configuration."""

import logging
import sys

from config_parser import ConfigError, load_config


def main(args: list[str]) -> int:
    """Load the configuration supplied on the command line."""
    if len(args) != 1:
        print("Usage: python3 pac-man.py config.json", file=sys.stderr)
        return 2

    logging.basicConfig(format="%(levelname)s: %(message)s")
    try:
        config = load_config(args[0])
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Configuration loaded ({len(config.level)} level(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
