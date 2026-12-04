-- SQLite schema for the raw WRDS extracts (data/momentum.db).
-- Each table is filled by the query of the same name in 01_extract.sql.
-- Months are integer yyyymm throughout; month_idx is derived later where needed.

DROP TABLE IF EXISTS crsp_monthly;
DROP TABLE IF EXISTS sp500_membership;
DROP TABLE IF EXISTS ff_factors;


-- Monthly stock returns for every permno that was ever an S&P 500 member.
-- ret is CRSP mthret, which already includes delisting returns.
CREATE TABLE crsp_monthly (
    permno  INTEGER NOT NULL,
    yyyymm  INTEGER NOT NULL,
    mthcaldt TEXT   NOT NULL,
    ret     REAL    NOT NULL,
    ticker  TEXT,
    PRIMARY KEY (permno, yyyymm)
);

CREATE INDEX idx_crsp_monthly_yyyymm ON crsp_monthly (yyyymm);


-- S&P 500 membership spells. Dates are ISO 'YYYY-MM-DD' text.
-- Current members have mbrenddt = '2025-12-31'.
-- A permno can have more than one spell (left and re-entered the index).
CREATE TABLE sp500_membership (
    permno     INTEGER NOT NULL,
    mbrstartdt TEXT    NOT NULL,
    mbrenddt   TEXT    NOT NULL,
    PRIMARY KEY (permno, mbrstartdt)
);


-- Fama-French monthly factors, in decimals (0.01 = 1%).
CREATE TABLE ff_factors (
    yyyymm INTEGER PRIMARY KEY,
    mktrf  REAL NOT NULL,
    rf     REAL NOT NULL,
    umd    REAL
);
