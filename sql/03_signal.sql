-- View: signal
-- 12-1 momentum for every (permno, yyyymm) in crsp_monthly.
-- Built on all of crsp_monthly, not just members, because the lookback can
-- start before the stock joined the index.
--
-- mom at formation month t is the compounded return over months t-11..t-1
-- (month t itself is skipped). RANGE on month_idx, not ROWS, so a missing
-- month shrinks the window instead of pulling in an older one; n_obs counts
-- the returns actually in the window and 04_ranks.sql requires n_obs = 11.
-- Note: LN(1 + ret) is NULL when ret = -1, so a -100% month would be left out
-- of the sum while still counted in n_obs.

DROP VIEW IF EXISTS signal;

CREATE VIEW signal AS
SELECT permno,
       yyyymm,
       month_idx,
       EXP(SUM(LN(1 + ret)) OVER lookback) - 1 AS mom,
       COUNT(ret) OVER lookback                AS n_obs
FROM (
    SELECT permno,
           yyyymm,
           (yyyymm / 100) * 12 + yyyymm % 100 AS month_idx,  -- integer division
           ret
    FROM crsp_monthly
)
WINDOW lookback AS (
    PARTITION BY permno
    ORDER BY month_idx
    RANGE BETWEEN 11 PRECEDING AND 1 PRECEDING
);
