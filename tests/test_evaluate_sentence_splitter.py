from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from tests.evaluate_sentence_splitter import main


@pytest.mark.parametrize(
    ("options", "expected_hit_rate"),
    [
        # the two calls in evaluate.sh
        ([], "0.5"),  # line-based: the first line is short, so its two sentences stay together and do not count
        (["--no-split-on-line-breaks", "--max-len", "0"], "1.0"),
    ],
)
def test_should_print_hit_rate(tmp_path: Path, options: list[str], expected_hit_rate: str) -> None:
    (tmp_path / "a.txt").write_text("Das ist ein Satz. Das ist noch ein Satz.\n")
    (tmp_path / "a.split").write_text("Das ist ein Satz.\nDas ist noch ein Satz.\n")
    (tmp_path / "b.txt").write_text("Hier steht ein Satz.\nUnd hier steht der letzte Satz.\n")
    (tmp_path / "b.split").write_text("Hier steht ein Satz.\nUnd hier steht der letzte Satz.\n")
    app = typer.Typer()
    app.command()(main)

    result = CliRunner().invoke(app, [str(tmp_path), "--spacy-model", "de_core_news_sm", *options])

    assert result.exit_code == 0, result.output
    assert result.stdout == expected_hit_rate
