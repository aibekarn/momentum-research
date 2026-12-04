"""Pull the Fama-French size and value factors from WRDS into the ff_size_value table only."""

import sqlite3
from pathlib import Path

import pandas as pd

from momentum.data import DB_PATH, SQL_DIR, fetch_from_wrds, split_named_queries

TABLE_NAME = 'ff_size_value'


def load_size_value(size_value: pd.DataFrame, schema_sql: str, db_path: Path) -> None:
    """Recreate the ff_size_value table and load the factors into it, leaving every other table alone."""
    con = sqlite3.connect(db_path)
    try:
        con.executescript(schema_sql)
        # append, so the column types and constraints in the schema file are kept
        size_value.to_sql(TABLE_NAME, con, if_exists='append', index=False)
        con.commit()
    finally:
        con.close()


def main() -> None:
    """Extract smb and hml from WRDS and load them into data/momentum.db."""
    if not DB_PATH.exists():
        raise FileNotFoundError(f'{DB_PATH} not found: run python -m momentum.data first')

    queries = split_named_queries((SQL_DIR / '05_extract_size_value.sql').read_text())
    schema_sql = (SQL_DIR / '05_size_value_schema.sql').read_text()

    # fetch before touching the database, so a WRDS failure leaves the old table intact
    size_value = fetch_from_wrds(queries)[TABLE_NAME]
    load_size_value(size_value, schema_sql, DB_PATH)

    print(f'{TABLE_NAME}: {len(size_value):,} rows, '
          f'{size_value["yyyymm"].min()}-{size_value["yyyymm"].max()}')
    print(f'Saved to {DB_PATH}')


if __name__ == '__main__':
    main()
