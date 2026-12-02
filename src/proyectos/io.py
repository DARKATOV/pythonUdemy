"""Terminal input/output.

Every project talks to the user through :class:`IO`, never through
``input()`` or ``print()`` directly, so the same code runs in the Rich
terminal app and in tests with scripted answers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from decimal import Decimal, InvalidOperation

from rich.console import Console, RenderableType
from rich.markup import escape


class IO(ABC):
    """Asks questions and shows output; validation is shared by every backend."""

    @abstractmethod
    def say(self, *renderables: RenderableType) -> None:
        """Shows text or Rich renderables."""

    @abstractmethod
    def ask(self, prompt: str) -> str:
        """Returns one raw answer."""

    def error(self, message: str) -> None:
        self.say(f'[bold red]✗[/] {message}')

    def ask_text(self, prompt: str, *, allow_empty: bool = False) -> str:
        while True:
            answer = self.ask(prompt).strip()
            if answer or allow_empty:
                return answer
            self.error('Escribe algo, por favor.')

    def ask_int(self, prompt: str, *, minimum: int | None = None, maximum: int | None = None) -> int:
        while True:
            answer = self.ask(prompt).strip()
            try:
                value = int(answer)
            except ValueError:
                self.error(f'«{escape(answer)}» no es un número entero.')
                continue
            if (minimum is not None and value < minimum) or (maximum is not None and value > maximum):
                self.error(f'Elige un número entre {minimum} y {maximum}.')
                continue
            return value

    def ask_amount(self, prompt: str) -> Decimal:
        """Reads a non-negative amount written as ``1234,56`` or ``1234.56``."""
        while True:
            answer = self.ask(prompt).strip().replace(' ', '').replace('€', '')
            normalized = answer.replace('.', '').replace(',', '.') if ',' in answer else answer
            try:
                value = Decimal(normalized)
            except InvalidOperation:
                self.error(f'«{escape(answer)}» no es una cantidad válida.')
                continue
            if not value.is_finite() or value < 0:
                self.error('La cantidad debe ser un número positivo.')
                continue
            return value

    def ask_choice(self, prompt: str, choices: Iterable[str]) -> str:
        options = list(choices)
        while True:
            answer = self.ask(f'{prompt} [{"/".join(options)}]').strip().lower()
            if answer in options:
                return answer
            self.error(f'Responde con una de estas opciones: {", ".join(options)}.')

    def confirm(self, prompt: str) -> bool:
        return self.ask_choice(prompt, ['s', 'n']) == 's'


class RichIO(IO):
    """Interactive terminal backed by Rich."""

    def __init__(self, console: Console | None = None) -> None:
        self.console = console or Console()

    def say(self, *renderables: RenderableType) -> None:
        self.console.print(*renderables)

    def ask(self, prompt: str) -> str:
        return self.console.input(f'[bold cyan]›[/] {escape(prompt)}: ')


class ScriptedIO(IO):
    """Answers from a list and records everything shown (tests and screenshots)."""

    def __init__(self, answers: Iterable[str], console: Console | None = None) -> None:
        self.answers = list(answers)
        self.console = console or Console(record=True, width=80, force_terminal=False, color_system=None)
        self.prompts: list[str] = []

    def say(self, *renderables: RenderableType) -> None:
        self.console.print(*renderables)

    def ask(self, prompt: str) -> str:
        if not self.answers:
            raise EOFError(f'No scripted answer left for: {prompt}')
        answer = self.answers.pop(0)
        self.prompts.append(prompt)
        self.console.print(f'[bold cyan]›[/] {escape(prompt)}: {escape(answer)}')
        return answer

    @property
    def output(self) -> str:
        """Plain text shown so far."""
        return self.console.export_text(clear=False)
