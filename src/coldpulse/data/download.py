"""Reproducible, checksum-verified dataset acquisition from Zenodo.

Raw data is never committed to git; this module downloads it and verifies each
file against the md5 values recorded in configs/dataset.json (taken from the
Zenodo record page).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from coldpulse.config import load_dataset_config, repo_root, setup_logging

log = logging.getLogger(__name__)


class ChecksumError(RuntimeError):
    """Downloaded or existing file does not match its expected md5."""


def md5_of(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.md5()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def verify_md5(path: str | Path, expected: str) -> bool:
    return md5_of(path).lower() == expected.lower()


def download_file(url: str, dest: Path, expected_md5: str, retries: int = 3, timeout: int = 60) -> Path:
    """Download url to dest (atomic via .part), verify md5. Skips if dest already valid."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and verify_md5(dest, expected_md5):
        log.info("Already present and verified: %s", dest.name)
        return dest

    part = dest.with_suffix(dest.suffix + ".part")
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            log.info("Downloading %s (attempt %d/%d)", dest.name, attempt, retries)
            req = urllib.request.Request(url, headers={"User-Agent": "ColdPulse-research/0.1"})
            with urllib.request.urlopen(req, timeout=timeout) as resp, part.open("wb") as out:
                while True:
                    block = resp.read(1 << 20)
                    if not block:
                        break
                    out.write(block)
            if not verify_md5(part, expected_md5):
                got = md5_of(part)
                part.unlink(missing_ok=True)
                raise ChecksumError(
                    f"md5 mismatch for {dest.name}: expected {expected_md5}, got {got}. "
                    "The Zenodo record may have been modified; see docs/RESEARCH_NOTES.md."
                )
            part.replace(dest)
            return dest
        except ChecksumError:
            raise
        except Exception as exc:  # network errors etc.
            last_err = exc
            log.warning("Download failed for %s: %s", dest.name, exc)
    raise RuntimeError(f"Could not download {dest.name} after {retries} attempts: {last_err}")


def safe_extract(zip_path: str | Path, dest_dir: str | Path) -> list[Path]:
    """Extract a zip, refusing members that would escape dest_dir (zip-slip)."""
    dest_dir = Path(dest_dir).resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[Path] = []
    with zipfile.ZipFile(zip_path) as zf:
        for member in zf.infolist():
            target = (dest_dir / member.filename).resolve()
            if dest_dir != target and dest_dir not in target.parents:
                raise ValueError(f"Unsafe path in zip: {member.filename}")
        zf.extractall(dest_dir)
        extracted = [dest_dir / m.filename for m in zf.infolist() if not m.is_dir()]
    return extracted


def download_dataset(dest: Path, names: list[str] | None = None, cfg: dict | None = None) -> dict:
    cfg = cfg or load_dataset_config()
    record_id = cfg["record"]["zenodo_record_id"]
    template = cfg["download_url_template"]
    dest = Path(dest)
    manifest = {
        "record": cfg["record"]["url"],
        "doi": cfg["record"]["doi"],
        "licence": cfg["record"]["licence"],
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": [],
    }
    for spec in cfg["files"]:
        if names and spec["name"] not in names:
            continue
        url = template.format(record_id=record_id, name=spec["name"])
        path = download_file(url, dest / spec["name"], spec["md5"])
        entry = {"name": spec["name"], "md5": spec["md5"], "bytes": path.stat().st_size, "md5_verified": True}
        if spec.get("extract"):
            target = dest / "extracted" / Path(spec["name"]).stem
            files = safe_extract(path, target)
            entry["extracted_to"] = str(target.relative_to(dest))
            entry["extracted_files"] = len(files)
        manifest["files"].append(entry)
    (dest / "DOWNLOAD_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Download the Zenodo 15130001 cold-storage dataset (md5-verified).")
    parser.add_argument("--dest", type=Path, default=repo_root() / "data" / "raw", help="Destination directory.")
    parser.add_argument("--files", nargs="*", help="Only these file names (default: all files in configs/dataset.json).")
    args = parser.parse_args(argv)
    setup_logging()
    try:
        manifest = download_dataset(args.dest, args.files)
    except (ChecksumError, RuntimeError) as exc:
        log.error("%s", exc)
        return 1
    log.info("Done: %d file(s) verified. Manifest: %s", len(manifest["files"]), args.dest / "DOWNLOAD_MANIFEST.json")
    log.info("Dataset licence: %s. Please cite: %s", manifest["licence"], manifest["doi"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
