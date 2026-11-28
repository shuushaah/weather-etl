import logging
import sqlite3
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path("data") / "weather.db"

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS hourly_weather (
    timestamp   TEXT PRIMARY KEY,
    temperature REAL,
    humidity    REAL,
    wind_speed  REAL
)
"""

UPSERT_SQL = """
INSERT INTO hourly_weather (timestamp, temperature, humidity, wind_speed)
VALUES (?, ?, ?, ?)
ON CONFLICT(timestamp) DO UPDATE SET
    temperature = excluded.temperature,
    humidity    = excluded.humidity,
    wind_speed  = excluded.wind_speed
"""


def load_weather(df: pd.DataFrame, db_path=DEFAULT_DB_PATH) -> int:
    """Upsert the DataFrame into SQLite. Returns the number of rows processed."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    rows = list(
        df[["timestamp", "temperature", "humidity", "wind_speed"]].itertuples(
            index=False, name=None
        )
    )

    with sqlite3.connect(db_path) as conn:
        conn.execute(CREATE_TABLE_SQL)
        conn.executemany(UPSERT_SQL, rows)

    logger.info("Upserted %d rows into %s", len(rows), db_path)
    return len(rows)


def count_rows(db_path=DEFAULT_DB_PATH) -> int:
    """Return the number of rows in the hourly_weather table."""
    with sqlite3.connect(db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM hourly_weather").fetchone()[0]