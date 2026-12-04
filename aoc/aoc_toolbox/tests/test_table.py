from aoc.cli import TableRow, _display_width, _format_duration, _render_table


def _row(name="Day  1", part_1="1", part_2="2", duration="1.00 ms"):
    return TableRow(
        name=name,
        part_1=part_1,
        part_1_symbol="✅",
        part_2=part_2,
        part_2_symbol="❌",
        duration=duration,
    )


def _line_widths(table: str) -> set[int]:
    return {_display_width(line) for line in table.splitlines()}


def test_every_line_has_the_same_width_when_answers_are_long():
    rows = [_row(part_1="6605396225322"), _row(name="Day  2", part_2="None")]

    table = _render_table(rows, total_time="2.00 ms", year=2025)

    assert len(_line_widths(table)) == 1


def test_every_line_has_the_same_width_when_answers_are_short():
    rows = [_row(part_1="-1", part_2="-1", duration="0.91 μs")]

    table = _render_table(rows, total_time="0.91 μs", year=2025)

    assert len(_line_widths(table)) == 1


def test_every_line_has_the_same_width_with_no_rows():
    table = _render_table([], total_time="0.00 s", year=2025)

    assert len(_line_widths(table)) == 1


def test_long_answers_are_shown_in_full():
    rows = [_row(part_1="6605396225322")]

    table = _render_table(rows, total_time="1.00 ms", year=2025)

    assert " 6605396225322 ║" in table


def test_emoji_count_as_two_columns():
    assert _display_width("🐍 ✅") == 5


def test_microseconds_are_scaled_by_a_million():
    assert _format_duration(0.0005) == "500.00 μs"
