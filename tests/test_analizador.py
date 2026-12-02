from proyectos import analizador
from proyectos.io import ScriptedIO


def test_analyze_counts_letters_and_words() -> None:
    report = analizador.analyze('Me gusta Python y me gusta programar.', ['A', 'e', 'p'])
    assert report.letter_counts == {'a': 4, 'e': 2, 'p': 2}
    assert report.word_count == 7
    assert report.first_letter == 'm'
    assert report.last_letter == 'r'
    assert report.reversed_words == 'programar. gusta me y Python gusta Me'
    assert report.mentions_python is True
    assert report.top_words[0] == ('gusta', 2)


def test_analyze_handles_empty_and_symbol_only_text() -> None:
    report = analizador.analyze('¡¿123?!', ['a'])
    assert report.word_count == 0
    assert report.first_letter is None
    assert report.last_letter is None
    assert report.mentions_python is False
    assert report.top_words == []


def test_python_must_be_a_whole_word() -> None:
    assert analizador.analyze('pythonista', []).mentions_python is False


def test_analyzer_run() -> None:
    io = ScriptedIO(['Hola mundo', 'o', 'xyz', 'm'])
    analizador.run(io)
    assert 'Letra «o»' in io.output
    assert 'Letra «x»' in io.output
    assert 'mundo Hola' in io.output
