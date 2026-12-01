import aoc


def _parse_requiring_input(lines: list[str]) -> list[str]:
    assert lines, "no input"
    return lines


def test_creating_a_solution_does_not_read_input():
    # Solutions are created at import time, which may be from a directory
    # without the input file (e.g. when pytest collects tests).
    aoc.Solution(
        day=99,
        part_1=len,
        part_2=len,
        parse_data=_parse_requiring_input,
    )


def test_input_is_read_next_to_source_file(tmp_path, monkeypatch):
    (tmp_path / "day99.txt").write_text("a\nb", encoding="utf-8")
    monkeypatch.chdir(tmp_path.parent)

    solution = aoc.Solution(
        day=99,
        part_1=len,
        part_2=len,
        parse_data=_parse_requiring_input,
        source_file=str(tmp_path / "day99.py"),
    )

    assert solution.data == ["a", "b"]


def test_trailing_newline_does_not_add_empty_line(tmp_path):
    (tmp_path / "day99.txt").write_text("a\n\nb\n", encoding="utf-8")

    solution = aoc.Solution(
        day=99,
        part_1=len,
        part_2=len,
        parse_data=_parse_requiring_input,
        source_file=str(tmp_path / "day99.py"),
    )

    assert solution.data == ["a", "", "b"]


def test_input_is_read_from_cwd_without_source_file(tmp_path, monkeypatch):
    (tmp_path / "day99.txt").write_text("a\nb", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    solution = aoc.Solution(
        day=99,
        part_1=len,
        part_2=len,
        parse_data=_parse_requiring_input,
    )

    assert solution.data == ["a", "b"]
