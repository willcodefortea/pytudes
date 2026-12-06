import runpy

from aoc.cli import cli, days_in_year
from typer.testing import CliRunner

runner = CliRunner()


def test_years_before_2025_have_25_days():
    assert days_in_year(2024) == 25


def test_years_from_2025_have_12_days():
    assert days_in_year(2025) == 12


def test_help_lists_every_command():
    result = runner.invoke(cli, ["--help"])

    for command in ("run", "init", "table", "create-readme"):
        assert command in result.output


def test_init_creates_solution_for_the_given_day(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    runner.invoke(cli, ["init", "3"])

    assert "day=3" in (tmp_path / "day03.py").read_text()


def test_init_creates_empty_input_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    runner.invoke(cli, ["init", "3"])

    assert (tmp_path / "day03.txt").read_text() == ""


def test_init_creates_test_input(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    runner.invoke(cli, ["init", "3"])

    solution = runpy.run_path(str(tmp_path / "day03.py"))
    assert "TEST_INPUT" in solution


def test_init_creates_part_1_test(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    runner.invoke(cli, ["init", "3"])

    solution = runpy.run_path(str(tmp_path / "day03.py"))
    assert callable(solution.get("test_part_1"))


def test_init_creates_part_2_test(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    runner.invoke(cli, ["init", "3"])

    solution = runpy.run_path(str(tmp_path / "day03.py"))
    assert callable(solution.get("test_part_2"))


def test_init_refuses_to_overwrite_without_force(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "day03.py").write_text("my solution")

    result = runner.invoke(cli, ["init", "3"])

    assert result.exit_code == 1


def test_init_overwrites_with_force(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "day03.py").write_text("my solution")

    runner.invoke(cli, ["init", "3", "--force"])

    assert "day=3" in (tmp_path / "day03.py").read_text()


def test_run_without_a_solution_exits_with_an_error(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    result = runner.invoke(cli, ["run", "3"])

    assert result.exit_code == 1
