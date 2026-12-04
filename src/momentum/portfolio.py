"""Turn the ranks and universe views into wide monthly weights (index yyyymm, columns permno)."""

import sqlite3
from pathlib import Path

import pandas as pd

TOP_N = 50  # size of both momentum portfolios
CONCENTRATED_N = 10  # the top group of the 80/20 portfolio
CONCENTRATED_SHARE = 0.8  # weight on the top group; the rest goes to ranks 11-50


def load_ranks(db_path: Path) -> pd.DataFrame:
    """Read the ranks view (one row per member per formation month)."""
    con = sqlite3.connect(db_path)
    try:
        return pd.read_sql_query('SELECT yyyymm, permno, rank FROM ranks', con)
    finally:
        con.close()


def load_members(db_path: Path) -> pd.DataFrame:
    """Read the universe view: every S&P 500 member at each month-end."""
    con = sqlite3.connect(db_path)
    try:
        return pd.read_sql_query('SELECT yyyymm, permno FROM universe', con)
    finally:
        con.close()


def to_wide(long_weights: pd.DataFrame) -> pd.DataFrame:
    """Pivot (yyyymm, permno, weight) rows to a yyyymm x permno table, 0 where not held."""
    wide = long_weights.pivot(index='yyyymm', columns='permno', values='weight')
    return wide.fillna(0.0).sort_index()


def equal_weight_top(ranks: pd.DataFrame, top_n: int = TOP_N) -> pd.DataFrame:
    """Equal weights across the top_n momentum ranks each month."""
    held = ranks[ranks['rank'] <= top_n]

    # divide by the actual count, not top_n, so a month with fewer ranked stocks still sums to 1
    n_held = held.groupby('yyyymm')['permno'].transform('count')

    return to_wide(held.assign(weight=1.0 / n_held))


def concentrated_80_20(ranks: pd.DataFrame,
                       top_n: int = TOP_N,
                       concentrated_n: int = CONCENTRATED_N,
                       concentrated_share: float = CONCENTRATED_SHARE) -> pd.DataFrame:
    """80% equally across ranks 1-10 and 20% equally across ranks 11-50 each month."""
    held = ranks[ranks['rank'] <= top_n]

    in_top_group = held['rank'] <= concentrated_n
    group_share = in_top_group.map({True: concentrated_share, False: 1.0 - concentrated_share})
    n_in_group = held.groupby(['yyyymm', in_top_group])['permno'].transform('count')

    return to_wide(held.assign(weight=group_share / n_in_group))


def equal_weight_members(members: pd.DataFrame) -> pd.DataFrame:
    """Benchmark: equal weights across all index members each month."""
    n_held = members.groupby('yyyymm')['permno'].transform('count')

    return to_wide(members.assign(weight=1.0 / n_held))
