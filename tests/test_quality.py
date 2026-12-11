import io
import zipfile

from coldpulse.app.quality import load_upload, minute_series, summarise

CSV = "date;time;temperature;humidity\n" + "".join(
    f"01.01.2025;00:00:{s:02d};4,0;80\n" for s in range(10)) + "01.01.2025;00:05:00;;80\n"


def test_zip_import_summary_and_gaps():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../x/SENSOR01.CSV", CSV)
    sensors = load_upload("a.zip", buf.getvalue())
    row = summarise(sensors).iloc[0]
    assert (row["sensor"], row["rows"], row["gaps"]) == ("SENSOR01", 11, 1)
    assert row["missing_temp_pct"] > 0
    assert minute_series(sensors["SENSOR01"][0]).isna().sum() == 5
