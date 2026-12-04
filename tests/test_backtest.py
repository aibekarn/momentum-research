"""Tests for run_backtest on small hand-built weights and returns."""

import numpy as np
import pandas as pd
import pytest

from momentum.backtest import run_backtest


def test_known_answer_two_stocks():
    """50/50 in two stocks: exact gross return, turnover, cost and net return."""
    weights = pd.DataFrame({1: [0.5, 0.5], 2: [0.5, 0.5]}, index=[195801, 195802])

    # the 195801 returns are deliberately huge: weights formed in 195801 must not earn them
    returns = pd.DataFrame({1: [9.00, 0.10, 0.04],
                            2: [9.00, -0.02, 0.06]}, index=[195801, 195802, 195803])

    result = run_backtest(weights, returns, cost_bps=10)

    assert list(result.index) == [195802, 195803]
    assert result['gross_ret'].tolist() == pytest.approx([0.04, 0.05])  # 0.5*0.10 + 0.5*(-0.02), ...
    # first month is bought from cash (turnover 1), then the weights do not change
    assert result['turnover'].tolist() == pytest.approx([1.0, 0.0])
    assert result['cost'].tolist() == pytest.approx([0.001, 0.0])  # 10 bps x turnover
    assert result['net_ret'].tolist() == pytest.approx([0.039, 0.05])


def test_rebalance_cost():
    """Going from 50/50 to 100/0 is turnover |1.0 - 0.5| + |0.0 - 0.5| = 1.0, charged at cost_bps."""
    weights = pd.DataFrame({1: [0.5, 1.0], 2: [0.5, 0.0]}, index=[195801, 195802])
    returns = pd.DataFrame({1: [0.00, 0.10, 0.07],
                            2: [0.00, -0.02, 0.06]}, index=[195801, 195802, 195803])

    result = run_backtest(weights, returns, cost_bps=25)

    # 195803 is held 100/0: gross is stock 1's 7% (50/50 would give 6.5%)
    assert result.loc[195803, 'gross_ret'] == pytest.approx(0.07)
    assert result.loc[195803, 'turnover'] == pytest.approx(1.0)
    assert result.loc[195803, 'cost'] == pytest.approx(1.0 * 25 / 10_000)  # 0.0025
    assert result.loc[195803, 'net_ret'] == pytest.approx(0.0675)


def test_no_look_ahead():
    """Changing returns in the last 3 months must not change any earlier portfolio return."""
    months = [195801 + i for i in range(12)] + [195901, 195902, 195903]  # 195801..195903
    rng = np.random.default_rng(0)
    weights = pd.DataFrame(rng.dirichlet(np.ones(4), size=len(months)),
                           index=months, columns=[1, 2, 3, 4])
    returns = pd.DataFrame(rng.normal(0.01, 0.05, size=(len(months), 4)),
                           index=months, columns=[1, 2, 3, 4])

    changed_returns = returns.copy()
    changed_returns.iloc[-3:] = 0.5

    original = run_backtest(weights, returns, cost_bps=10)
    changed = run_backtest(weights, changed_returns, cost_bps=10)

    earlier_months = original.index[original.index < months[-3]]
    assert len(earlier_months) == len(months) - 4  # every holding month before the change
    pd.testing.assert_frame_equal(original.loc[earlier_months], changed.loc[earlier_months])
    assert not original.loc[months[-3]:].equals(changed.loc[months[-3]:])  # the change did reach the end


def test_missing_next_month_return_counts_as_zero():
    """A held stock with no return in the holding month contributes 0."""
    weights = pd.DataFrame({1: [0.5], 2: [0.5]}, index=[195801])
    returns = pd.DataFrame({1: [0.01, 0.10], 2: [0.01, np.nan]}, index=[195801, 195802])

    result = run_backtest(weights, returns, cost_bps=0)

    assert result.loc[195802, 'gross_ret'] == pytest.approx(0.05)  # 0.5*0.10 + 0.5*0
    assert result.loc[195802, 'missing_weight'] == pytest.approx(0.5)
