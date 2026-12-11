"""Bundle committed reports and paper files into one ZIP. Nothing is recomputed."""
import hashlib
import io
import zipfile
from pathlib import Path

SOURCES = ("reports", "paper", "docs/PAPER_EVIDENCE.md", "docs/DATASET_AUDIT_REPORT.md", "docs/DATA_QUALITY_REPORT.md",
           "docs/PHYSICS_MODEL_REPORT.md", "docs/MODEL_REPORT.md", "docs/MODEL_EVALUATION_REPORT.md")


def bundle_files(root: Path) -> list[Path]:
    found = []
    for name in SOURCES:
        p = root / name
        found += [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file()]
    return sorted(found)


def build_bundle(root: Path) -> bytes:
    files = bundle_files(root)
    if not files:
        raise FileNotFoundError("No committed reports found.")
    buf, sums = io.BytesIO(), []
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            data, rel = f.read_bytes(), f.relative_to(root).as_posix()
            zf.writestr(rel, data)
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
        zf.writestr("checksums.txt", "\n".join(sums) + "\n")
    return buf.getvalue()
