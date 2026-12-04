-- Extract queries, run on WRDS (Postgres).
-- Each query returns exactly the columns of the SQLite table it is named after
-- in schema.sql, so the result can be loaded as is.
-- Window: 195601 to 202512 (returns start two years before the 1958 backtest
-- so the first 12-1 signals have a full history).


-- name: crsp_monthly
-- Only permnos that were ever in the index, to keep the pull small.
-- Membership itself is applied per month in 02_universe.sql, not here.
-- Rows with a NULL mthret are dropped, so a missing month is simply absent:
-- the signal's COUNT = 11 rule then counts only real returns.
SELECT CAST(m.permno AS INTEGER) AS permno,
       CAST(m.yyyymm AS INTEGER) AS yyyymm,
       TO_CHAR(m.mthcaldt, 'YYYY-MM-DD') AS mthcaldt,
       m.mthret                  AS ret,
       m.ticker                  AS ticker
FROM crsp.msf_v2 AS m
WHERE m.permno IN (SELECT DISTINCT permno FROM crsp.dsp500list_v2)
  AND m.yyyymm BETWEEN 195601 AND 202512
  AND m.mthret IS NOT NULL
ORDER BY permno, yyyymm;


-- name: sp500_membership
-- All spells are kept; 02_universe.sql decides which months each spell covers.
SELECT CAST(s.permno AS INTEGER)            AS permno,
       TO_CHAR(s.mbrstartdt, 'YYYY-MM-DD')  AS mbrstartdt,
       TO_CHAR(s.mbrenddt, 'YYYY-MM-DD')    AS mbrenddt
FROM crsp.dsp500list_v2 AS s
ORDER BY permno, mbrstartdt;


-- name: ff_factors
-- year and month are stored as doubles in ff.factors_monthly.
SELECT CAST(f.year AS INTEGER) * 100 + CAST(f.month AS INTEGER) AS yyyymm,
       f.mktrf AS mktrf,
       f.rf    AS rf,
       f.umd   AS umd
FROM ff.factors_monthly AS f
WHERE CAST(f.year AS INTEGER) * 100 + CAST(f.month AS INTEGER) BETWEEN 195601 AND 202512
ORDER BY yyyymm;
