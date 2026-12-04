-- View: universe
-- S&P 500 members at each month-end from 195801 (the backtest start).
-- A stock is a member in month yyyymm if its month-end date mthcaldt falls
-- inside one of its membership spells. Members with no return that month have
-- no crsp_monthly row, so they are not in the universe (same rule as
-- checks/member_count.sql).

DROP VIEW IF EXISTS universe;

CREATE VIEW universe AS
SELECT c.permno,
       c.yyyymm,
       c.mthcaldt,
       c.ret,
       c.ticker
FROM crsp_monthly AS c
JOIN sp500_membership AS s
  ON s.permno = c.permno
 AND s.mbrstartdt <= c.mthcaldt
 AND c.mthcaldt <= s.mbrenddt
WHERE c.yyyymm >= 195801;
