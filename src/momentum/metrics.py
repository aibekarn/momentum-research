"""Performance metrics for monthly return series indexed by yyyymm."""

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

MONTHS_PER_YEAR = 12
NEWEY_WEST_LAGS = 6  # HAC lags for the alpha/beta t-stats


def load_factors(db_path: Path) -> pd.DataFrame:
    """Read the Fama-French factors (mktrf, rf, umd in decimals), indexed by yyyymm."""
    con = sqlite3.connect(db_path)
    try:
        factors = pd.read_sql_query('SELECT yyyymm, mktrf, rf, umd FROM ff_factors', con)
    finally:
        con.close()
    return factors.set_index('yyyymm').sort_index()


def cagr(returns: pd.Series) -> float:
    """Compound annual growth rate of a monthly return series."""
    growth = (1 + returns).prod()
    n_years = len(returns) / MONTHS_PER_YEAR
    return growth ** (1 / n_years) - 1


def annual_volatility(returns: pd.Series) -> float:
    """Standard deviation of monthly returns, annualised by sqrt(12)."""
    return returns.std() * np.sqrt(MONTHS_PER_YEAR)


def sharpe_ratio(excess_returns: pd.Series) -> float:
    """Mean over standard deviation of monthly excess returns, annualised by sqrt(12)."""
    return excess_returns.mean() / excess_returns.std() * np.sqrt(MONTHS_PER_YEAR)


def max_drawdown(returns: pd.Series) -> float:
    """Largest peak-to-trough fall in cumulative wealth, as a negative fraction."""
    wealth = (1 + returns).cumprod()
    # the starting wealth of 1 counts as a peak, so a loss in the first month is a drawdown
    peak = wealth.cummax().clip(lower=1.0)
    return (wealth / peak - 1).min()


def alpha_beta(excess_returns: pd.Series, mktrf: pd.Series) -> dict[str, float]:
    """OLS of excess returns on mktrf: annualised alpha, beta and Newey-West t-stats."""
    x = sm.add_constant(mktrf.rename('mktrf'))
    # coefficients are plain OLS; only the standard errors are HAC (Bartlett kernel),
    # because monthly strategy returns are autocorrelated
    fit = sm.OLS(excess_returns, x).fit(cov_type='HAC', cov_kwds={'maxlags': NEWEY_WEST_LAGS})
    return {'alpha_annual': fit.params['const'] * MONTHS_PER_YEAR,  # monthly alpha x 12
            'alpha_t': fit.tvalues['const'],
            'beta': fit.params['mktrf'],
            'beta_t': fit.tvalues['mktrf']}


def factor_regression(excess_returns: pd.Series, factors: pd.DataFrame,
                      factor_columns: list[str]) -> pd.Series:
    """OLS of excess returns on the given factor columns, with Newey-West t-stats."""
    month_factors = factors.reindex(excess_returns.index)[factor_columns]
    if month_factors.isna().any().any():
        raise ValueError(f'factors are missing some months for {factor_columns}')

    x = sm.add_constant(month_factors)
    fit = sm.OLS(excess_returns, x).fit(cov_type='HAC', cov_kwds={'maxlags': NEWEY_WEST_LAGS})

    result = {'alpha_annual': fit.params['const'] * MONTHS_PER_YEAR,  # monthly alpha x 12
              'alpha_t': fit.tvalues['const']}
    for column in factor_columns:
        result[column] = fit.params[column]
        result[f'{column}_t'] = fit.tvalues[column]
    result['r_squared'] = fit.rsquared
    return pd.Series(result)


def summarise(returns: pd.Series, factors: pd.DataFrame,
              turnover: pd.Series | None = None) -> pd.Series:
    """All metrics for one strategy's monthly (net) returns."""
    months_factors = factors.reindex(returns.index)
    if months_factors[['mktrf', 'rf']].isna().any().any():
        raise ValueError('ff_factors is missing mktrf or rf for some return months')

    excess_returns = returns - months_factors['rf']
    metrics = {'start': returns.index.min(),
               'end': returns.index.max(),
               'n_months': len(returns),
               'cagr': cagr(returns),
               'volatility': annual_volatility(returns),
               'sharpe': sharpe_ratio(excess_returns),
               'max_drawdown': max_drawdown(returns),
               'mean_turnover': turnover.mean() if turnover is not None else np.nan}
    metrics.update(alpha_beta(excess_returns, months_factors['mktrf']))
    return pd.Series(metrics)
