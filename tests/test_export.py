import io
import zipfile

from coldpulse.app.export import build_bundle


def test_bundle_has_files_and_checksums(tmp_path):
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "a.md").write_text("x")
    with zipfile.ZipFile(io.BytesIO(build_bundle(tmp_path))) as zf:
        assert zf.namelist() == ["reports/a.md", "checksums.txt"]
