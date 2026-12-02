"""Command line entry point."""

from proyectos import __version__


def main() -> int:
    print(f'proyectos {__version__}')
    return 0
