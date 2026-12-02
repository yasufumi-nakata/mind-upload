"""Build the byte-reproducible Python zip app and public SHA-256 file."""

import hashlib
import io
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MEMBERS = ("__init__.py", "catalog.json", "challenge.py", "challenges.json", "client.py", "gateway.py", "gpu.py",
           "review-key.json", "seal.mjs", "tasks.py")
ENTRY = "from participation.client import main\nraise SystemExit(main())\n"


def build():
    output = io.BytesIO()
    output.write(b"#!/usr/bin/env python3\n")
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as archive:
        sources = {"__main__.py": ENTRY}
        for name in MEMBERS:
            sources["participation/" + name] = (ROOT / "participation" / name).read_text(encoding="utf-8")
        for name, source in sorted(sources.items()):
            info = zipfile.ZipInfo(name, (2026, 11, 30, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.encode("utf-8"))
    target = ROOT / "contribute" / "mindupload.pyz"
    target.parent.mkdir(exist_ok=True)
    data = output.getvalue()
    target.write_bytes(data)
    checksum = hashlib.sha256(data).hexdigest()
    target.with_suffix(".pyz.sha256").write_bytes(f"{checksum}  {target.name}\n".encode("ascii"))
    print(checksum, target.name)


if __name__ == "__main__":
    build()
