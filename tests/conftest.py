from collections.abc import Callable

import pytest

from proyectos.io import ScriptedIO


@pytest.fixture
def scripted() -> Callable[..., ScriptedIO]:
    """Builds a ScriptedIO that answers with the given strings in order."""
    return lambda *answers: ScriptedIO(list(answers))
