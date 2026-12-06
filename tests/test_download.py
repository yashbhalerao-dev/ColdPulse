import zipfile

import pytest

from coldpulse.data.download import ChecksumError, download_file, md5_of, safe_extract, verify_md5


def test_md5_and_verify(tmp_path):
    p = tmp_path / "f.bin"
    p.write_bytes(b"hello")
    assert md5_of(p) == "5d41402abc4b2a76b9719d911017c592"
    assert verify_md5(p, "5D41402ABC4B2A76B9719D911017C592")
    assert not verify_md5(p, "0" * 32)


def test_download_file_via_file_url_and_checksum(tmp_path):
    src = tmp_path / "src.bin"
    src.write_bytes(b"hello")
    dest = tmp_path / "out" / "dst.bin"
    out = download_file(src.as_uri(), dest, "5d41402abc4b2a76b9719d911017c592")
    assert out.read_bytes() == b"hello"
    # second call is a no-op because the file already verifies
    download_file("file:///does/not/exist", dest, "5d41402abc4b2a76b9719d911017c592")


def test_download_rejects_wrong_checksum_and_leaves_no_file(tmp_path):
    src = tmp_path / "src.bin"
    src.write_bytes(b"hello")
    dest = tmp_path / "dst.bin"
    with pytest.raises(ChecksumError):
        download_file(src.as_uri(), dest, "0" * 32)
    assert not dest.exists() and not dest.with_suffix(".bin.part").exists()


def test_safe_extract_blocks_zip_slip(tmp_path):
    z = tmp_path / "evil.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("../escape.txt", "x")
    with pytest.raises(ValueError):
        safe_extract(z, tmp_path / "dest")
    assert not (tmp_path / "escape.txt").exists()


def test_safe_extract_normal(tmp_path):
    z = tmp_path / "ok.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("Raw/a.csv", "x")
    files = safe_extract(z, tmp_path / "dest")
    assert (tmp_path / "dest" / "Raw" / "a.csv").is_file() and len(files) == 1
