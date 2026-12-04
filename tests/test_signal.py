"""Tests for the signal view in sql/03_signal.sql on a toy crsp_monthly table."""

import math
import sqlite3
from pathlib import Path

import pytest

SQL_DIR = Path(__file__).resolve().parents[1] / 'sql'


def month_list(start: int, n_months: int) -> list[int]:
    """n_months consecutive yyyymm values starting at start."""
    months = []
    year, month = divmod(start, 100)
    for _ in range(n_months):
        months.append(year * 100 + month)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def make_db(rows: list[tuple[int, int, float]]) -> sqlite3.Connection:
    """In-memory database with the real schema, the given (permno, yyyymm, ret) rows and the view."""
    con = sqlite3.connect(':memory:')
    con.executescript((SQL_DIR / 'schema.sql').read_text())
    con.executemany('INSERT INTO crsp_monthly (permno, yyyymm, mthcaldt, ret) VALUES (?, ?, ?, ?)',
                    [(permno, yyyymm, f'{yyyymm // 100}-{yyyymm % 100:02d}-28', ret)
                     for permno, yyyymm, ret in rows])
    con.executescript((SQL_DIR / '03_signal.sql').read_text())
    return con


def get_signal(con: sqlite3.Connection, permno: int, yyyymm: int) -> tuple[float, int]:
    """(mom, n_obs) for one stock-month."""
    return con.execute('SELECT mom, n_obs FROM signal WHERE permno = ? AND yyyymm = ?',
                       (permno, yyyymm)).fetchone()


def test_mom_uses_t_minus_11_to_t_minus_1():
    """mom at 195801 compounds 195702..195712 and ignores 195701 (t-12) and 195801 (t)."""
    months = month_list(195701, 13)  # 195701 .. 195801
    returns = {month: 0.01 * (i + 1) for i, month in enumerate(months)}  # all different
    returns[195701] = 5.0  # t-12: outside the window, would be obvious if included
    returns[195801] = 5.0  # t itself: skipped, would be obvious if included
    con = make_db([(1, month, ret) for month, ret in returns.items()])

    mom, n_obs = get_signal(con, 1, 195801)

    window = month_list(195702, 11)  # 195702 .. 195712
    expected = math.prod(1 + returns[month] for month in window) - 1
    assert n_obs == 11
    assert mom == pytest.approx(expected)


def test_missing_month_gives_fewer_than_11_obs():
    """A gap in the lookback shrinks n_obs instead of reaching back to an older month."""
    months = [month for month in month_list(195601, 31) if month != 195706]  # 195601..195807, no 195706
    con = make_db([(1, month, 0.01) for month in months])

    # 195706 is inside the 195801 window; with ROWS instead of RANGE this would still be 11
    mom, n_obs = get_signal(con, 1, 195801)
    assert n_obs == 10
    assert mom == pytest.approx(1.01 ** 10 - 1)

    # by 195807 the gap has left the window, so the count is back to 11
    assert get_signal(con, 1, 195807)[1] == 11
