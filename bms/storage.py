"""SQLite kayıt katmanı."""
import sqlite3
from contextlib import closing
from dataclasses import astuple
from pathlib import Path

import pandas as pd

from .alarms import Alarm
from .simulator import Reading

SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (
    run_id TEXT, step INTEGER, cell INTEGER,
    voltage REAL, current REAL, temperature REAL, soc REAL);
CREATE TABLE IF NOT EXISTS alarms (
    run_id TEXT, step INTEGER, kind TEXT, cell INTEGER, level TEXT, value REAL);
CREATE INDEX IF NOT EXISTS idx_readings ON readings (run_id, step);
"""


class Storage:
    def __init__(self, path: str = "data/telemetry.db"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        with closing(self._connect()) as con:
            con.executescript(SCHEMA)

    def _connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def save(self, run_id: str, readings: list[Reading], new_alarms: list[Alarm]):
        with closing(self._connect()) as con, con:
            con.executemany("INSERT INTO readings VALUES (?,?,?,?,?,?,?)",
                            [(run_id, *astuple(r)) for r in readings])
            con.executemany("INSERT INTO alarms VALUES (?,?,?,?,?,?)",
                            [(run_id, readings[0].step, *astuple(a)) for a in new_alarms])

    def readings(self, run_id: str, last_steps: int | None = None) -> pd.DataFrame:
        query = "SELECT * FROM readings WHERE run_id = ?"
        params: list = [run_id]
        if last_steps:
            query += " AND step > (SELECT MAX(step) FROM readings WHERE run_id = ?) - ?"
            params += [run_id, last_steps]
        with closing(self._connect()) as con:
            return pd.read_sql_query(query + " ORDER BY step, cell", con, params=params)

    def alarms(self, run_id: str) -> pd.DataFrame:
        with closing(self._connect()) as con:
            return pd.read_sql_query(
                "SELECT step, kind, cell, level, value FROM alarms "
                "WHERE run_id = ? ORDER BY step DESC", con, params=[run_id])
