"""Tests for the portfolio weights on toy ranks."""

import numpy as np
import pandas as pd
import pytest

from momentum.portfolio import concentrated_80_20, equal_weight_members, equal_weight_top

MONTHS = [195801, 195802, 195803]
N_STOCKS = 60


def make_ranks() -> pd.DataFrame:
    """Toy ranks: 60 stocks ranked 1..60 in a different random order each month."""
    rng = np.random.default_rng(0)
    frames = [pd.DataFrame({'yyyymm': month,
                            'permno': np.arange(1, N_STOCKS + 1),
                            'rank': rng.permutation(N_STOCKS) + 1})
              for month in MONTHS]
    return pd.concat(frames, ignore_index=True)


def ranks_by_permno(ranks: pd.DataFrame, month: int) -> pd.Series:
    """Rank of each permno in one month."""
    return ranks[ranks['yyyymm'] == month].set_index('permno')['rank']


def test_weights_sum_to_one_every_month():
    """All three portfolios are fully invested every month."""
    ranks = make_ranks()
    portfolios = [equal_weight_top(ranks),
                  concentrated_80_20(ranks),
                  equal_weight_members(ranks[['yyyymm', 'permno']])]

    for weights in portfolios:
        assert list(weights.index) == MONTHS
        assert weights.sum(axis=1).tolist() == pytest.approx([1.0] * len(MONTHS))


def test_top_50_has_50_equal_weights():
    """Equal-weight top 50 holds exactly ranks 1-50 at 1/50 each."""
    ranks = make_ranks()
    weights = equal_weight_top(ranks)

    for month in MONTHS:
        rank = ranks_by_permno(ranks, month)
        month_weights = weights.loc[month].reindex(rank.index, fill_value=0.0)

        assert month_weights[rank <= 50].tolist() == pytest.approx([1 / 50] * 50)
        assert (month_weights[rank > 50] == 0).all()


def test_80_20_gives_80_percent_to_top_10():
    """80/20 puts 8% on each of ranks 1-10 and 0.5% on each of ranks 11-50."""
    ranks = make_ranks()
    weights = concentrated_80_20(ranks)

    for month in MONTHS:
        rank = ranks_by_permno(ranks, month)
        month_weights = weights.loc[month].reindex(rank.index, fill_value=0.0)

        assert month_weights[rank <= 10].sum() == pytest.approx(0.8)
        assert month_weights[rank <= 10].tolist() == pytest.approx([0.08] * 10)
        assert month_weights[(rank > 10) & (rank <= 50)].tolist() == pytest.approx([0.005] * 40)
        assert (month_weights[rank > 50] == 0).all()
