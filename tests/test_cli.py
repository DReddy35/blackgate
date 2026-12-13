import pytest

from blackgate import __version__
from blackgate.cli import main


def test_help_lists_subcommands(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for command in ("run", "grade", "report", "validate-task"):
        assert command in out


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"blackgate {__version__}"


def test_stub_subcommand_reports_not_implemented(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["validate-task", "tasks/own-001"]) == 2
    assert "not implemented" in capsys.readouterr().err
