-- Returns a row for each month from 195801 with fewer than 490 or more than 510
-- S&P 500 members at month-end. No rows = OK.
-- A member is a crsp_monthly row whose mthcaldt falls inside one of its
-- membership spells (mbrstartdt <= mthcaldt <= mbrenddt). Members with no
-- return that month have no row, so they are not counted.
-- Months come from ff_factors so that a month with no members at all still shows up.
SELECT f.yyyymm,
       COUNT(DISTINCT c.permno) AS n_members
FROM ff_factors AS f
LEFT JOIN crsp_monthly AS c
       ON c.yyyymm = f.yyyymm
      AND EXISTS (SELECT 1
                  FROM sp500_membership AS s
                  WHERE s.permno = c.permno
                    AND s.mbrstartdt <= c.mthcaldt
                    AND c.mthcaldt <= s.mbrenddt)
WHERE f.yyyymm >= 195801
GROUP BY f.yyyymm
HAVING COUNT(DISTINCT c.permno) < 490
    OR COUNT(DISTINCT c.permno) > 510
ORDER BY f.yyyymm;
