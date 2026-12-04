-- Returns a row for each (permno, yyyymm) that appears more than once in crsp_monthly.
-- No rows = OK.
SELECT permno,
       yyyymm,
       COUNT(*) AS n_rows
FROM crsp_monthly
GROUP BY permno, yyyymm
HAVING COUNT(*) > 1
ORDER BY permno, yyyymm;
