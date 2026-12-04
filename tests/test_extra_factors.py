"""Tests for loading the size and value factors into their own table."""

import sqlite3
from pathlib import Path

import pandas as pd

from momentum.extra_factors import load_size_value

SQL_DIR = Path(__file__).resolve().parents[1] / 'sql'


def test_load_replaces_only_ff_size_value(tmp_path):
    """Loading twice keeps one copy of the rows and leaves the other tables untouched."""
    db_path = tmp_path / 'toy.db'
    con = sqlite3.connect(db_path)
    con.executescript((SQL_DIR / 'schema.sql').read_text())
    con.execute('INSERT INTO ff_factors VALUES (195601, 0.01, 0.002, 0.03)')
    con.commit()
    con.close()

    schema_sql = (SQL_DIR / '05_size_value_schema.sql').read_text()
    size_value = pd.DataFrame({'yyyymm': [195601, 195602],
                               'smb': [0.01, -0.02],
                               'hml': [0.003, 0.004]})
    load_size_value(size_value, schema_sql, db_path)
    load_size_value(size_value, schema_sql, db_path)

    con = sqlite3.connect(db_path)
    loaded = con.execute('SELECT yyyymm, smb, hml FROM ff_size_value ORDER BY yyyymm').fetchall()
    ff_factors = con.execute('SELECT * FROM ff_factors').fetchall()
    con.close()

    assert loaded == [(195601, 0.01, 0.003), (195602, -0.02, 0.004)]
    assert ff_factors == [(195601, 0.01, 0.002, 0.03)]
