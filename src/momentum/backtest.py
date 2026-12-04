"""Monthly backtest: weights formed at month t earn returns in t+1, net of trading costs."""

import sqlite3
from pathlib import Path

import pandas as pd


def load_returns(db_path: Path) -> pd.DataFrame:
    """Read crsp_monthly into a wide returns table (index yyyymm, columns permno)."""
    con = sqlite3.connect(db_path)
    try:
        long_returns = pd.read_sql_query('SELECT yyyymm, permno, ret FROM crsp_monthly', con)
    finally:
        con.close()
    return long_returns.pivot(index='yyyymm', columns='permno', values='ret').sort_index()


def to_month_idx(yyyymm: pd.Index) -> pd.Index:
    """Convert yyyymm to a running month count, so consecutive months differ by 1."""
    return (yyyymm // 100) * 12 + yyyymm % 100


def next_month(yyyymm: pd.Index) -> pd.Index:
    """Return the calendar month after each yyyymm (195812 -> 195901)."""
    is_december = yyyymm % 100 == 12
    return pd.Index(yyyymm + 1).where(~is_december, yyyymm + 89)


def run_backtest(weights: pd.DataFrame, returns: pd.DataFrame, cost_bps: float) -> pd.DataFrame:
    """Hold weights formed at t over t+1 and return gross/net returns per holding month."""
    # Output columns: gross_ret, turnover, cost, net_ret, and missing_weight (weight held
    # in stocks with no return that month). Turnover at t is sum |w_t - w_(t-1)|, traded
    # at the end of t, so its cost is charged in t+1 alongside the return it pays for.
    weights = weights.sort_index().fillna(0.0)

    # turnover compares each row with the previous one, so the months must have no gaps
    if not (to_month_idx(weights.index).to_series().diff().dropna() == 1).all():
        raise ValueError('weights must have one row for every consecutive month')

    previous_weights = weights.shift(1).fillna(0.0)  # first month is bought from cash
    turnover = (weights - previous_weights).abs().sum(axis=1)

    # move each row to the month it is held in
    held = weights.set_axis(next_month(weights.index), axis=0)
    turnover = turnover.set_axis(held.index)

    # a holding month past the end of the data has no returns at all, so it is dropped
    # rather than counted as a month of zero returns
    in_data = held.index.isin(returns.index)
    held = held[in_data]
    turnover = turnover[in_data]

    held_returns = returns.reindex(index=held.index, columns=held.columns)
    missing_weight = (held * held_returns.isna()).sum(axis=1)

    # a held stock with no next-month return earns 0 (delisting returns are already in ret)
    gross_ret = (held * held_returns.fillna(0.0)).sum(axis=1)
    cost = turnover * cost_bps / 10_000

    result = pd.DataFrame({'gross_ret': gross_ret,
                           'turnover': turnover,
                           'cost': cost,
                           'net_ret': gross_ret - cost,
                           'missing_weight': missing_weight})
    result.index.name = 'yyyymm'
    return result
