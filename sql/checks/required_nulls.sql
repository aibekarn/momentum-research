-- Returns a row for each required column that has NULLs. No rows = OK.
-- Required = NOT NULL in schema.sql (ticker and umd are allowed to be NULL).
SELECT table_name, column_name, n_null
FROM (
    SELECT 'crsp_monthly' AS table_name, 'permno' AS column_name,
           SUM(permno IS NULL) AS n_null FROM crsp_monthly
    UNION ALL
    SELECT 'crsp_monthly', 'yyyymm', SUM(yyyymm IS NULL) FROM crsp_monthly
    UNION ALL
    SELECT 'crsp_monthly', 'mthcaldt', SUM(mthcaldt IS NULL) FROM crsp_monthly
    UNION ALL
    SELECT 'crsp_monthly', 'ret', SUM(ret IS NULL) FROM crsp_monthly
    UNION ALL
    SELECT 'sp500_membership', 'permno', SUM(permno IS NULL) FROM sp500_membership
    UNION ALL
    SELECT 'sp500_membership', 'mbrstartdt', SUM(mbrstartdt IS NULL) FROM sp500_membership
    UNION ALL
    SELECT 'sp500_membership', 'mbrenddt', SUM(mbrenddt IS NULL) FROM sp500_membership
    UNION ALL
    SELECT 'ff_factors', 'yyyymm', SUM(yyyymm IS NULL) FROM ff_factors
    UNION ALL
    SELECT 'ff_factors', 'mktrf', SUM(mktrf IS NULL) FROM ff_factors
    UNION ALL
    SELECT 'ff_factors', 'rf', SUM(rf IS NULL) FROM ff_factors
)
WHERE n_null > 0
ORDER BY table_name, column_name;
