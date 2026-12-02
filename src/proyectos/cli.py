"""``proyectos``: a Rich menu to run the six projects."""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

from rich.panel import Panel
from rich.table import Table

from proyectos import __version__, adivina, ahorcado, analizador, cerveza, comisiones, recetario
from proyectos.io import IO, RichIO


@dataclass(frozen=True)
class Project:
    day: int
    slug: str
    module: ModuleType

    @property
    def title(self) -> str:
        return str(self.module.TITLE)

    @property
    def concepts(self) -> str:
        return str(self.module.CONCEPTS)


PROJECTS = (
    Project(1, 'cerveza', cerveza),
    Project(2, 'comisiones', comisiones),
    Project(3, 'analizador', analizador),
    Project(4, 'adivina', adivina),
    Project(5, 'ahorcado', ahorcado),
    Project(6, 'recetario', recetario),
)


def runner(project: Project, recipes: Path | None) -> Callable[[IO], None]:
    if project.module is recetario:
        return lambda io: recetario.run(io, recipes)
    run: Callable[[IO], None] = project.module.run
    return run


def menu_table() -> Table:
    table = Table(title_style='bold', header_style='bold cyan', expand=False)
    table.add_column('#', justify='right', style='cyan')
    table.add_column('Proyecto', style='bold')
    table.add_column('Qué practica', style='dim')
    for project in PROJECTS:
        table.add_row(str(project.day), project.title, project.concepts)
    table.add_row('0', 'Salir', '')
    return table


def menu(io: IO, recipes: Path | None = None) -> None:
    io.say(
        Panel.fit(
            '[bold]Seis proyectos de Python[/], uno por cada día del curso.\n'
            '[dim]Elige un número; Ctrl+C para salir en cualquier momento.[/]',
            title=f'proyectos {__version__}',
            border_style='cyan',
        ),
    )
    while True:
        io.say(menu_table())
        choice = io.ask_int('¿Qué proyecto quieres abrir?', minimum=0, maximum=len(PROJECTS))
        if choice == 0:
            io.say('¡Hasta pronto! 👋')
            return
        project = PROJECTS[choice - 1]
        io.say(f'\n[bold cyan]── Día {project.day} · {project.title} ──[/]')
        runner(project, recipes)(io)
        io.say('')


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='proyectos',
        description='Seis pequeños proyectos de Python con un menú de terminal.',
    )
    parser.add_argument(
        'proyecto',
        nargs='?',
        choices=[p.slug for p in PROJECTS],
        help='abre un proyecto directamente en lugar del menú',
    )
    parser.add_argument('--recetario', type=Path, metavar='CARPETA', help='carpeta del recetario')
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    return parser


def main(argv: list[str] | None = None, io: IO | None = None) -> int:
    args = build_parser().parse_args(argv)
    io = io or RichIO()
    try:
        if args.proyecto:
            project = next(p for p in PROJECTS if p.slug == args.proyecto)
            runner(project, args.recetario)(io)
        else:
            menu(io, args.recetario)
    except (KeyboardInterrupt, EOFError):
        io.say('\n¡Hasta pronto! 👋')
    return 0
