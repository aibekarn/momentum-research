"""Pull the raw CRSP and Fama-French data from WRDS into data/momentum.db."""

import sqlite3
from pathlib import Path

import pandas as pd
import wrds

PROJECT_ROOT = Path(__file__).resolve().parents[2]  # src/momentum/data.py -> project root
SQL_DIR = PROJECT_ROOT / 'sql'
DB_PATH = PROJECT_ROOT / 'data' / 'momentum.db'

NAME_LABEL = '-- name:'  # marks the start of each query in 01_extract.sql
VIEW_FILES = ['02_universe.sql', '03_signal.sql', '04_ranks.sql']  # in order: ranks reads the other two


def split_named_queries(sql_text: str) -> dict[str, str]:
    """Split a SQL file into {name: query} on its '-- name: <table>' labels."""
    queries = {}
    current_name = None
    current_lines = []

    for line in sql_text.splitlines():
        if line.startswith(NAME_LABEL):
            if current_name is not None:
                queries[current_name] = '\n'.join(current_lines)
            current_name = line[len(NAME_LABEL):].strip()
            current_lines = []
        elif current_name is not None:  # lines before the first label are the file header
            current_lines.append(line)

    if current_name is not None:
        queries[current_name] = '\n'.join(current_lines)

    # the driver runs one statement at a time, so drop the trailing semicolon
    return {name: query.strip().rstrip(';') for name, query in queries.items()}


def fetch_from_wrds(queries: dict[str, str]) -> dict[str, pd.DataFrame]:
    """Run each query on WRDS and return the results by name."""
    db = wrds.Connection()
    try:
        results = {}
        for name, query in queries.items():
            print(f'Fetching {name} ...')
            results[name] = db.raw_sql(query)
    finally:
        db.close()
    return results


def load_into_sqlite(results: dict[str, pd.DataFrame], schema_sql: str, db_path: Path) -> None:
    """Recreate the tables from the schema and load each result into the table of the same name."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    try:
        con.executescript(schema_sql)
        for name, df in results.items():
            # append, so the column types and constraints in schema.sql are kept
            df.to_sql(name, con, if_exists='append', index=False)
        con.commit()
    finally:
        con.close()


def create_views(sql_dir: Path, db_path: Path) -> None:
    """Create the universe, signal and ranks views from their SQL files."""
    con = sqlite3.connect(db_path)
    try:
        for file_name in VIEW_FILES:
            con.executescript((sql_dir / file_name).read_text())
        con.commit()
    finally:
        con.close()


def main() -> None:
    """Extract everything from WRDS and rebuild data/momentum.db."""
    queries = split_named_queries((SQL_DIR / '01_extract.sql').read_text())
    schema_sql = (SQL_DIR / 'schema.sql').read_text()

    # fetch everything before touching the database, so a WRDS failure leaves the old one intact
    results = fetch_from_wrds(queries)
    load_into_sqlite(results, schema_sql, DB_PATH)
    create_views(SQL_DIR, DB_PATH)

    for name, df in results.items():
        print(f'{name}: {len(df):,} rows')
    print(f'Saved to {DB_PATH}')


if __name__ == '__main__':
    main()
