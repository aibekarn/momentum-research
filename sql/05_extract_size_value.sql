-- Extract query for the size and value factors, run on WRDS (Postgres).
-- Kept separate from 01_extract.sql so the existing tables do not have to be re-pulled.
-- Returns exactly the columns of ff_size_value in 05_size_value_schema.sql.
-- Window: 195601 to 202512, the same as ff_factors.


-- name: ff_size_value
-- year and month are stored as doubles in ff.factors_monthly; yyyymm is built as in ff_factors.
-- smb and hml are in decimals, like mktrf and rf.
SELECT CAST(f.year AS INTEGER) * 100 + CAST(f.month AS INTEGER) AS yyyymm,
       f.smb AS smb,
       f.hml AS hml
FROM ff.factors_monthly AS f
WHERE CAST(f.year AS INTEGER) * 100 + CAST(f.month AS INTEGER) BETWEEN 195601 AND 202512
ORDER BY yyyymm;
