"""Local SQLite alert history for the replay page (v2.0 item). Local file only; replay alerts, never live alarms."""
import sqlite3
from pathlib import Path

import pandas as pd

COLUMNS = ("time", "threshold_c", "horizon_min", "observed_c", "forecast_c", "state")


def connect(path) -> sqlite3.Connection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    con.execute("CREATE TABLE IF NOT EXISTS alerts (time TEXT, threshold_c REAL, horizon_min INTEGER, observed_c REAL, "
                "forecast_c REAL, state TEXT, PRIMARY KEY (time, threshold_c, horizon_min))")
    return con


def save_alert(con, alert: dict) -> None:
    """Idempotent: revisiting the same replay time, threshold and horizon overwrites, never duplicates."""
    vals = [str(alert["time"]) if k == "time" else alert[k] for k in COLUMNS]
    vals = [None if (isinstance(v, float) and v != v) else v for v in vals]
    con.execute("INSERT OR REPLACE INTO alerts VALUES (?,?,?,?,?,?)", vals)
    con.commit()


def load_alerts(con) -> pd.DataFrame:
    return pd.read_sql_query("SELECT * FROM alerts ORDER BY time", con)


def clear_alerts(con) -> None:
    con.execute("DELETE FROM alerts")
    con.commit()
