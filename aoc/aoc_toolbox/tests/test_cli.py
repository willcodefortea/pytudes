from aoc.cli import days_in_year


def test_years_before_2025_have_25_days():
    assert days_in_year(2024) == 25


def test_years_from_2025_have_12_days():
    assert days_in_year(2025) == 12
