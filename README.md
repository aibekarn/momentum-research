# 12-1 Momentum in the S&P 500 (CRSP, 1958–2025)

A survivorship-free backtest of cross-sectional momentum among S&P 500 stocks, built on CRSP data via WRDS. The data layer is SQL (SQLite with window functions), the backtest is vectorised pandas/NumPy, and every core step is unit-tested.

**Question:** Does 12-1 momentum beat the market within the S&P 500 once the backtest is done properly (point-in-time membership, delisted stocks, no look-ahead, transaction costs)? And where do its returns come from?

## Key findings

1. **Momentum beat the market over the full sample.** An equal-weight portfolio of the 50 highest-momentum S&P 500 stocks returned **16.0% a year vs 11.0% for the market** (1958–2025, net of 10 bps costs), with a Sharpe ratio of 0.65 vs 0.49 and a CAPM alpha of **4.5% a year (t = 3.5)**.
2. **That alpha is the standard momentum premium, not a new edge.** Adding the Fama–French momentum factor (UMD) to the regression removes it completely: the UMD loading is 0.50 (t = 16.8) and alpha falls to 0.1% (t = 0.1). The strategy captures roughly half of the long-short momentum premium, long-only and within large caps.
3. **Nearly all of the outperformance came before 2000.** From 1958 to 1999 the top-50 portfolio returned 21.5% a year vs 12.8% for the market; from 2000 to 2025 it returned 7.6% vs 8.3%, behind both the market and an equal-weight portfolio of all members.
4. **Concentration does not help.** Putting 80% of the weight in the top 10 stocks (80/20) gives the same long-run return with more volatility, a lower Sharpe ratio (0.57) and a deeper drawdown (−65%).
5. **Momentum does not protect in crashes.** The top-50 portfolio fell 56% from May 2008 to February 2009. In the April 2009 rebound it gained 0.1% while the market rose 10% — the well-known "momentum crash", when past losers rally hardest.
6. **The edge survives realistic costs, but not high ones.** Alpha reaches zero at about 74 bps per unit of turnover for the top 50 (64 bps for 80/20).

## Results

All results are monthly, holding months February 1958 – December 2025 (815 months), net of 10 bps × turnover. The market is Fama–French `mktrf + rf`. Alpha is annualised (monthly alpha × 12); all t-stats use Newey–West standard errors with 6 lags.

![Growth of $1, net of 10 bps costs](reports/figures/cumulative_returns.png)

### Performance

| Portfolio | CAGR | Volatility | Sharpe | Max drawdown | Turnover / month | CAPM alpha / yr (t) | Beta (t) |
|---|---|---|---|---|---|---|---|
| Top 50 equal-weight | 15.97% | 19.40% | 0.65 | −55.9% | 0.59 | 4.45% (3.53) | 1.09 (29.9) |
| 80/20 | 15.89% | 23.76% | 0.57 | −65.0% | 0.70 | 4.57% (2.30) | 1.19 (24.2) |
| Equal-weight benchmark | 12.45% | 16.84% | 0.53 | −55.7% | 0.01 | 1.12% (1.50) | 1.06 (49.7) |
| Market | 11.03% | 15.21% | 0.49 | −50.3% | – | – | – |

$1 invested in February 1958 grew to about $23,400 in the top-50 portfolio, $22,400 in 80/20, $2,900 in the equal-weight benchmark and $1,200 in the market.

### Sub-periods

| Portfolio | CAGR 1958–1999 | Sharpe 1958–1999 | CAGR 2000–2025 | Sharpe 2000–2025 |
|---|---|---|---|---|
| Top 50 equal-weight | 21.45% | 0.81 | 7.64% | 0.39 |
| 80/20 | 23.15% | 0.77 | 5.07% | 0.25 |
| Equal-weight benchmark | 14.09% | 0.54 | 9.85% | 0.52 |
| Market | 12.77% | 0.50 | 8.27% | 0.47 |

The post-2000 weakness matches the academic literature on momentum: two large reversals (the dot-com unwind in 2000–2002 and the 2009 crash) and a generally weaker premium in large US stocks since then.

### Factor regressions

Net excess returns regressed on the market (CAPM), market + momentum, and the Carhart four-factor model (market, size, value, momentum).

| Portfolio | Model | Alpha / yr (t) | Market | SMB | HML | UMD | R² |
|---|---|---|---|---|---|---|---|
| Top 50 | CAPM | 4.45% (3.53) | 1.09 | | | | 0.73 |
| | CAPM + UMD | 0.11% (0.12) | 1.17 | | | 0.50 (16.8) | 0.86 |
| | Four-factor | −0.65% (−0.73) | 1.13 | 0.30 (8.5) | 0.12 (3.5) | 0.52 (18.6) | 0.89 |
| 80/20 | CAPM | 4.57% (2.30) | 1.19 | | | | 0.59 |
| | CAPM + UMD | −0.97% (−0.58) | 1.30 | | | 0.64 (13.7) | 0.73 |
| | Four-factor | −1.18% (−0.73) | 1.22 | 0.41 (6.8) | 0.02 (0.3) | 0.65 (15.3) | 0.75 |
| Equal-weight benchmark | CAPM | 1.12% (1.50) | 1.06 | | | | 0.91 |
| | CAPM + UMD | 2.58% (3.59) | 1.03 | | | −0.17 (−5.5) | 0.93 |
| | Four-factor | 0.97% (1.97) | 1.05 | 0.13 (2.8) | 0.26 (7.6) | −0.12 (−4.9) | 0.96 |

How to read this:

- **Both momentum portfolios load strongly on UMD**, which confirms the signal really captures momentum. Once UMD is included, no significant alpha is left. The slightly negative four-factor alphas are about the size of the trading-cost drag, since UMD itself is a cost-free paper portfolio.
- **80/20 is more momentum, not better momentum:** a higher UMD loading, but no extra alpha after adjusting for it.
- **The equal-weight benchmark has the opposite profile:** positive size and value loadings and a *negative* momentum loading. Rebalancing to equal weights every month means trimming winners and topping up losers, which is the reverse of momentum.

### Cost sensitivity

| Portfolio | Cost (bps) | CAGR | Sharpe | Alpha / yr (t) |
|---|---|---|---|---|
| Top 50 | 0 | 16.77% | 0.68 | 5.16% (4.10) |
| | 10 | 15.97% | 0.65 | 4.45% (3.53) |
| | 25 | 14.76% | 0.59 | 3.40% (2.69) |
| | 50 | 12.78% | 0.50 | 1.65% (1.30) |
| 80/20 | 0 | 16.86% | 0.60 | 5.40% (2.73) |
| | 10 | 15.89% | 0.57 | 4.57% (2.30) |
| | 25 | 14.45% | 0.51 | 3.31% (1.66) |
| | 50 | 12.09% | 0.43 | 1.21% (0.61) |

Break-even cost (alpha = 0): **74 bps** per unit of turnover for the top 50 and **64 bps** for 80/20. Turnover is about 0.6–0.7 a month, so each 10 bps of cost takes roughly 0.7–0.8% a year off returns.

## Data

All data comes from WRDS and is pulled by code. Raw data is not included in this repository (CRSP licence terms); the database rebuilds from one command (see [Reproduce](#reproduce)).

| Source | Table | Used for |
|---|---|---|
| CRSP monthly stock file (CIZ format) | `crsp.msf_v2` | Monthly total returns (`mthret`), month-end dates |
| CRSP S&P 500 constituents | `crsp.dsp500list_v2` | Point-in-time membership spells (start and end dates) |
| Fama–French factors | `ff.factors_monthly` | Risk-free rate, market, SMB, HML, UMD |

Notes:

- **Delisted stocks are included.** In CRSP's CIZ format, `mthret` already includes the delisting return in a stock's final month, so no separate delisting table is needed.
- **Stocks are identified by PERMNO**, CRSP's permanent security ID, not by ticker (tickers change and get reused).
- **The S&P 500 holds about 505 securities**, not 500, because some companies have two share classes in the index.
- **Sample:** returns are extracted from January 1956, giving the first signals a full history. The backtest starts in January 1958, after the index moved to 500 stocks in 1957. CRSP data ends in December 2025.
- The extract covers about 690,000 stock-months for every stock that was ever in the index, the full membership history (2,084 spells), and 840 months of factors.

## Method

**Universe.** At each month-end *t*, the universe is the stocks that were S&P 500 members on that date: `mbrstartdt <= month-end date <= mbrenddt`. Using point-in-time membership (rather than today's constituents) together with delisted stocks avoids survivorship bias.

**Signal (12-1 momentum).** For each stock at formation month *t*, momentum is the compounded return over months *t*−11 to *t*−1, skipping the most recent month *t* (to avoid the short-term reversal effect):

```
mom_t = exp( Σ ln(1 + r_s), s = t−11 … t−1 ) − 1
```

A stock is only ranked if all 11 monthly returns in the window exist. The lookback uses a stock's full return history, including months before it joined the index.

**Portfolios** (formed at the end of month *t* from the stocks ranked by `mom`):

- **Top 50 equal-weight:** the 50 highest-momentum members, 2% each.
- **80/20:** 80% spread equally across ranks 1–10 (8% each) and 20% across ranks 11–50 (0.5% each).
- **Equal-weight benchmark:** every member at equal weight, rebalanced monthly.

**Timing.** Weights formed at the end of month *t* earn the returns of month *t*+1. Holding months run from February 1958 to December 2025.

**Transaction costs.** Turnover at *t* is Σ|w_t − w_(t−1)| (buys plus sells, on target weights). The cost, `cost_bps × turnover`, is charged in the holding month *t*+1. The first portfolio is bought from cash.

**Metrics.**

- CAGR and annualised volatility.
- Sharpe ratio on excess returns (strategy minus the risk-free rate, annualised by √12).
- Maximum drawdown.
- Mean monthly turnover.
- Factor regressions (OLS) with Newey–West (HAC) standard errors, 6 lags.

## SQL layer

The data work happens in SQL, in numbered files that run in order.

| File | Engine | What it does |
|---|---|---|
| `sql/01_extract.sql` | Postgres (WRDS) | Three named queries: returns for every stock ever in the index (not filtered to membership months, so signals can use pre-membership history); all membership spells; Fama–French factors with an integer `yyyymm` key |
| `sql/schema.sql` | SQLite | Tables with primary keys on (`permno`, `yyyymm`) and (`permno`, `mbrstartdt`), `NOT NULL` constraints, and an index on `yyyymm` |
| `sql/02_universe.sql` | SQLite | View `universe`: point-in-time members via a date-range join between returns and membership spells |
| `sql/03_signal.sql` | SQLite | View `signal`: 12-1 momentum with window functions, `SUM(LN(1 + ret))` and `COUNT(ret)` over `RANGE BETWEEN 11 PRECEDING AND 1 PRECEDING` on a running month index |
| `sql/04_ranks.sql` | SQLite | View `ranks`: members with a full 11-month window, ranked with `ROW_NUMBER() OVER (PARTITION BY yyyymm ORDER BY mom DESC, permno)` |
| `sql/05_extract_size_value.sql`, `sql/05_size_value_schema.sql` | Postgres / SQLite | SMB and HML, loaded into a separate table for the four-factor regressions |
| `sql/checks/*.sql` | SQLite | Data-quality checks that return rows only when something is wrong (see below) |

Two design choices worth noting:

- **`RANGE`, not `ROWS`.** The window is defined on `month_idx = (yyyymm / 100) × 12 + yyyymm % 100`, a running month counter with no gaps at year-ends. With `RANGE`, a missing month shrinks the window (and the stock is not ranked) instead of silently reaching back to an older return, as `ROWS` would.
- **All months are joined on the integer key `yyyymm`**, because CRSP month-end dates and Fama–French dates (first of the month) don't match exactly.

## Testing

Tests run on small hand-built datasets created inside each test, so they need no CRSP access and run in CI (GitHub Actions: `ruff check` and `pytest` on every push).

| Area | What is tested |
|---|---|
| Signal (SQL) | The real `schema.sql` and `03_signal.sql` run on an in-memory SQLite table: momentum uses exactly months *t*−11 to *t*−1, ignoring large returns planted in months *t* and *t*−12; a missing month reduces `n_obs` below 11 |
| Backtest | Known-answer test with a 900% return planted in the formation month (it must not be earned); rebalance cost at a different cost level; no look-ahead (changing the last 3 months' returns leaves every earlier result unchanged); a missing next-month return counts as 0 |
| Portfolios | Weights sum to 1 every month; the top 50 holds exactly ranks 1–50 at 2% each; 80/20 gives 8% to each of ranks 1–10 and 0.5% to each of ranks 11–50 |
| Metrics | Hand-checked CAGR, Sharpe and drawdown; simulated returns recover the true beta and four-factor loadings; a missing factor month raises an error instead of being dropped |

The signal tests were also run against deliberately broken versions of `03_signal.sql`, and each mistake was caught:

| Deliberate bug | Caught by |
|---|---|
| `ROWS` instead of `RANGE` | missing-month test |
| Window includes month *t* | both signal tests |
| Window reaches back to *t*−12 | both signal tests |

**Data checks** (`sql/checks/`), which all return no rows on the full database:

- no duplicate (`permno`, `yyyymm`);
- between 490 and 510 members at every month-end from 1958;
- no NULLs in required columns.

A manual spot check also matches the signal view: Apple's momentum for December 2015 computed by hand in pandas equals the SQL value (0.0899648).

## Assumptions and limitations

- **Flat transaction cost.** 10 bps per unit of turnover in the main results. Real costs were much higher in the 1960s–80s and vary by stock; the cost-sensitivity table shows how results change.
- **Turnover ignores drift.** It is measured on target weights. Between rebalances, weights move with prices, so the trades needed to get back to target differ slightly from this measure (usually more for a strategy that sells its winners). This is also why the equal-weight benchmark shows turnover of only 0.01.
- **Missing returns.** A held stock with no return in the holding month earns 0. Where CRSP has no delisting return, a delisting month is treated as 0 rather than with an assumed loss, which slightly flatters returns.
- **Membership requires a return.** A member with no return in month *t* is not in that month's universe.
- **A −100% return** makes `LN(1 + ret)` undefined. It is left out of the sum but still counted. This can only happen in a stock's final month, so it does not affect rankings.
- **UMD is a different portfolio.** It is long-short, built from all US stocks, and cost-free. The strategies here are long-only, large-cap and net of costs, so a partial UMD loading and a small negative four-factor alpha are expected.
- **No shorting, leverage, sector or risk controls.** These are simple long-only portfolios meant to measure the effect, not trading strategies.

## Repository structure

```
momentum-research/
├── sql/
│   ├── schema.sql                  SQLite tables
│   ├── 01_extract.sql              WRDS extract queries (Postgres)
│   ├── 02_universe.sql             point-in-time universe view
│   ├── 03_signal.sql               12-1 momentum view (window functions)
│   ├── 04_ranks.sql                monthly ranks view
│   ├── 05_extract_size_value.sql   SMB/HML extract
│   ├── 05_size_value_schema.sql    SMB/HML table
│   └── checks/                     data-quality queries
├── src/momentum/
│   ├── data.py                     WRDS → SQLite pipeline, creates the views
│   ├── extra_factors.py            loads SMB/HML into their own table
│   ├── portfolio.py                top 50, 80/20 and benchmark weights
│   ├── backtest.py                 vectorised backtest with costs
│   └── metrics.py                  CAGR, Sharpe, drawdown, factor regressions
├── tests/                          pytest suite on toy data
├── notebooks/01_results.ipynb      results, chart, cost sensitivity, factor regressions
├── reports/figures/                saved charts
└── .github/workflows/ci.yml        lint and tests on every push
```

## Reproduce

Requirements: Python 3.11+, and a WRDS account with access to CRSP and the Fama–French factors.

```bash
git clone https://github.com/aibekarn/momentum-research.git
cd momentum-research
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

python -m momentum.data            # pulls from WRDS, builds data/momentum.db with tables and views
python -m momentum.extra_factors   # adds SMB/HML for the factor regressions

for f in sql/checks/*.sql; do echo "== $f"; sqlite3 data/momentum.db < "$f"; done   # should print no rows
pytest

jupyter notebook notebooks/01_results.ipynb
```

`python -m momentum.data` asks for your WRDS username and password the first time (with two-factor approval) and offers to save them in `~/.pgpass`. If you rebuild the main database, run `python -m momentum.extra_factors` again afterwards.
