"""Shared helpers. All data here is SYNTHETIC and used ONLY to test code paths.
It is never used to produce, display or report any research result."""
import pandas as pd
import pytest

from coldpulse.config import load_audit_config


@pytest.fixture
def cfg():
    return load_audit_config()


def write_logger(path, rows, headers_at=(0,)):
    """rows: list of (date, time, temp, hum) strings. Inserts header lines at given row indices."""
    lines = []
    for i, r in enumerate(rows):
        if i in headers_at:
            lines.append("date;time;temperature;humidity")
        lines.append(";".join(r))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_df(times, temps, hums=None):
    return pd.DataFrame({"timestamp": pd.to_datetime(times), "temperature": temps,
                         "humidity": hums if hums is not None else [50.0] * len(temps)})
