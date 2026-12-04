"""Tests for the performance metrics on simulated and hand-checked toy series."""

import numpy as np
import pandas as pd
import pytest

from momentum.metrics import (
    alpha_beta,
    cagr,
    factor_regression,
    max_drawdown,
    sharpe_ratio,
    summarise,
)


def test_alpha_beta_recovers_simulated_values():
    """r = 0.001 + 1.5 x market + small noise gives beta ~ 1.5 and monthly alpha ~ 0.001."""
    rng = np.random.default_rng(0)
    market = pd.Series(rng.normal(0.005, 0.04, size=600))
    noise = rng.normal(0.0, 0.002, size=600)
    returns = 0.001 + 1.5 * market + noise

    result = alpha_beta(returns, market)

    assert result['beta'] == pytest.approx(1.5, abs=0.01)
    assert result['alpha_annual'] == pytest.approx(0.001 * 12, abs=0.003)
    assert result['beta_t'] > 100  # tiny noise, so beta is very precisely estimated


def test_max_drawdown_hand_checked():
    """Wealth 1.1, 0.88, 1.1, 0.55, 1.1: worst fall is from the 1.1 peak to 0.55 = -50%."""
    returns = pd.Series([0.10, -0.20, 0.25, -0.50, 1.00])
    assert max_drawdown(returns) == pytest.approx(-0.50)


def test_max_drawdown_counts_first_month_loss():
    """A loss in the very first month is measured from the starting wealth of 1."""
    returns = pd.Series([-0.10, 0.05])
    assert max_drawdown(returns) == pytest.approx(-0.10)


def test_cagr_hand_checked():
    """24 months that grow 1 to 1.21 is 10% a year."""
    returns = pd.Series([0.21] + [0.0] * 23)
    assert cagr(returns) == pytest.approx(0.10)


def test_sharpe_hand_checked():
    """Excess returns 1% and 3%: mean 0.02, std 0.01414, so Sharpe = sqrt(2) x sqrt(12)."""
    excess_returns = pd.Series([0.01, 0.03])
    assert sharpe_ratio(excess_returns) == pytest.approx(np.sqrt(2) * np.sqrt(12))


def test_summarise_subtracts_rf():
    """Sharpe and alpha in the summary are on returns minus rf, matched by month."""
    months = [195801, 195802, 195803, 195804]
    factors = pd.DataFrame({'mktrf': [0.01, -0.02, 0.03, 0.00],
                            'rf': [0.004, 0.004, 0.004, 0.004]}, index=months)
    returns = pd.Series([0.014, 0.034, 0.024, 0.044], index=months)  # excess = 1%, 3%, 2%, 4%

    summary = summarise(returns, factors)

    assert summary['sharpe'] == pytest.approx(sharpe_ratio(returns - 0.004))
    assert np.isnan(summary['mean_turnover'])  # no turnover given


def test_factor_regression_recovers_loadings():
    """r = 0.002 + 1.1 mktrf + 0.4 smb - 0.3 hml + 0.5 umd + small noise recovers every loading."""
    rng = np.random.default_rng(0)
    months = range(600)
    factors = pd.DataFrame(rng.normal(0.0, 0.04, size=(600, 4)), index=months,
                           columns=['mktrf', 'smb', 'hml', 'umd'])
    returns = (0.002 + 1.1 * factors['mktrf'] + 0.4 * factors['smb'] - 0.3 * factors['hml']
               + 0.5 * factors['umd'] + rng.normal(0.0, 0.002, size=600))

    result = factor_regression(returns, factors, ['mktrf', 'smb', 'hml', 'umd'])

    assert result['alpha_annual'] == pytest.approx(0.002 * 12, abs=0.003)
    assert result[['mktrf', 'smb', 'hml', 'umd']].tolist() == pytest.approx([1.1, 0.4, -0.3, 0.5],
                                                                             abs=0.01)
    assert result['r_squared'] > 0.99


def test_factor_regression_capm_matches_alpha_beta():
    """With only mktrf, factor_regression gives the same alpha, beta and t-stats as alpha_beta."""
    rng = np.random.default_rng(1)
    factors = pd.DataFrame({'mktrf': rng.normal(0.005, 0.04, size=300)})
    returns = 0.001 + 0.9 * factors['mktrf'] + rng.normal(0.0, 0.02, size=300)

    result = factor_regression(returns, factors, ['mktrf'])
    expected = alpha_beta(returns, factors['mktrf'])

    assert result['alpha_annual'] == pytest.approx(expected['alpha_annual'])
    assert result['alpha_t'] == pytest.approx(expected['alpha_t'])
    assert result['mktrf'] == pytest.approx(expected['beta'])
    assert result['mktrf_t'] == pytest.approx(expected['beta_t'])


def test_factor_regression_rejects_missing_factor_months():
    """A return month with no factor value raises instead of being silently dropped."""
    factors = pd.DataFrame({'mktrf': [0.01, 0.02, np.nan, 0.01]}, index=[1, 2, 3, 4])
    returns = pd.Series([0.01, 0.03, 0.00, 0.02], index=[1, 2, 3, 4])

    with pytest.raises(ValueError):
        factor_regression(returns, factors, ['mktrf'])
