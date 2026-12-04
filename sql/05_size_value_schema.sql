-- SQLite table for the Fama-French size and value factors (data/momentum.db).
-- Filled by the query of the same name in 05_extract_size_value.sql.
-- Drops and recreates only this table; crsp_monthly, sp500_membership, ff_factors
-- and the views are left untouched. Join to ff_factors on yyyymm.

DROP TABLE IF EXISTS ff_size_value;


-- Fama-French SMB and HML, in decimals (0.01 = 1%).
CREATE TABLE ff_size_value (
    yyyymm INTEGER PRIMARY KEY,
    smb    REAL NOT NULL,
    hml    REAL NOT NULL
);
