import pandas as pd

from conftest import write_logger
from coldpulse.data.loader import discover_logger_files, read_logger_csv, read_table_generic


def test_read_logger_handles_repeated_headers_and_bad_lines(tmp_path):
    p = tmp_path / "s1.csv"
    rows = [("01.02.2025", "10:00:00", "4.5", "80.0"),
            ("01.02.2025", "10:00:05", "4,6", "81.0"),        # decimal comma accepted
            ("01.02.2025", "10:00:10", "nan", "81.5"),         # NaN literal, not 'unparseable'
            ("01.02.2025", "10:00:15", "abc", "82.0"),         # unparseable temperature
            ("garbage line", "", "", ""),                      # malformed
            ("01.02.2025", "10:00:20", "4.7", "82.5")]
    write_logger(p, rows, headers_at=(0, 3))
    df, st = read_logger_csv(p)
    assert st.header_lines == 2
    assert st.malformed_lines == 1
    assert st.rows_loaded == 5
    assert st.temperature_unparseable == 1
    assert df["temperature"].isna().sum() == 2
    assert df["temperature"].iloc[1] == 4.6
    assert df["timestamp"].iloc[0] == pd.Timestamp("2025-02-01 10:00:00")


def test_rows_without_timestamp_are_counted_not_loaded(tmp_path):
    p = tmp_path / "s.csv"
    p.write_text("date;time;temperature;humidity\n;;nan;nan\n01.02.2025;10:00:00;4.0;70\n", encoding="utf-8")
    df, st = read_logger_csv(p)
    assert st.rows_without_timestamp == 1 and len(df) == 1


def test_row_order_preserved(tmp_path):
    p = tmp_path / "s.csv"
    write_logger(p, [("01.02.2025", "10:00:10", "4", "70"), ("01.02.2025", "10:00:00", "4", "70")])
    df, _ = read_logger_csv(p)
    assert df["timestamp"].iloc[0] > df["timestamp"].iloc[1]


def test_discover_skips_macosx_and_dotfiles(tmp_path):
    (tmp_path / "__MACOSX").mkdir()
    (tmp_path / "__MACOSX" / "a.csv").write_text("x")
    (tmp_path / "._b.csv").write_text("x")
    (tmp_path / "good.csv").write_text("x")
    assert [p.name for p in discover_logger_files(tmp_path)] == ["good.csv"]


def test_read_table_generic_sniffs_separator(tmp_path):
    p = tmp_path / "t.csv"
    p.write_text("a;b\n1;2\n3;4\n", encoding="utf-8")
    assert list(read_table_generic(p).columns) == ["a", "b"]
    p2 = tmp_path / "t2.csv"
    p2.write_text("a,b\n1,2\n", encoding="utf-8")
    assert list(read_table_generic(p2).columns) == ["a", "b"]


def test_discover_matches_uppercase_csv_extension(tmp_path):
    (tmp_path / "SENSOR01.CSV").write_text("x")
    (tmp_path / "sensor02.csv").write_text("x")
    (tmp_path / "notes.txt").write_text("x")
    assert [p.name for p in discover_logger_files(tmp_path)] == ["SENSOR01.CSV", "sensor02.csv"]
