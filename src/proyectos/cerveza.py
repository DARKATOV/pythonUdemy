"""Día 1 · Generador del nombre de tu cerveza (strings e input)."""

from __future__ import annotations

from rich.markup import escape
from rich.panel import Panel

from proyectos.io import IO

TITLE = 'Nombre de tu cerveza'
CONCEPTS = 'strings, input, concatenación'


def beer_name(city: str, color: str) -> str:
    """Joins a city and a colour into a beer name: ``Lisboa Ámbar``."""
    words = f'{city} {color}'.split()
    return ' '.join(word[:1].upper() + word[1:].lower() for word in words)


def run(io: IO) -> None:
    io.say('[bold]Te diremos el nombre de tu cerveza ideal.[/]')
    city = io.ask_text('¿Qué ciudad te gustaría visitar?')
    color = io.ask_text('¿Cuál es tu color favorito?')
    io.say(
        Panel.fit(
            f'[bold yellow]🍺 {escape(beer_name(city, color))}[/]', title='Tu cerveza', border_style='yellow'
        )
    )
