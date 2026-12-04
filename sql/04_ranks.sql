-- View: ranks
-- Members at formation month t ranked by 12-1 momentum, 1 = highest.
-- Only stocks with all 11 lookback returns are ranked. Ties are broken by
-- permno so the ranking is deterministic. Portfolios formed at t are held in t+1.

DROP VIEW IF EXISTS ranks;

CREATE VIEW ranks AS
SELECT u.permno,
       u.yyyymm,
       u.ticker,
       sig.mom,
       sig.n_obs,
       ROW_NUMBER() OVER (PARTITION BY u.yyyymm
                          ORDER BY sig.mom DESC, u.permno) AS rank
FROM universe AS u
JOIN signal AS sig
  ON sig.permno = u.permno
 AND sig.yyyymm = u.yyyymm
WHERE sig.n_obs = 11;
