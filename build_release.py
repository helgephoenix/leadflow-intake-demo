"""Reproducible, allowlisted offline release of the synthetic LeadFlow demo."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
import zipfile
from pathlib import Path

VERSION = "0.2.0"
FILES = ("README.md", "build_release.py", "leadflow.py", "test_leadflow.py", "test_release.py")
ZIP_DATE = (2020, 1, 1, 0, 0, 0)
ROOT = Path(__file__).resolve().parent


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def info(name: str) -> zipfile.ZipInfo:
    item = zipfile.ZipInfo(name, ZIP_DATE)
    item.compress_type = zipfile.ZIP_DEFLATED
    item.create_system = 3
    item.external_attr = 0o100644 << 16
    return item


def build_release(destination: Path, root: Path = ROOT) -> dict:
    """Construct an atomic deterministic ZIP; never recursively archive a directory."""
    destination = Path(destination)
    inputs = {}
    for name in FILES:
        path = root / name
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"Required regular source is absent: {name}")
        # All allowlisted inputs are text; normalize Windows CRLF to portable LF.
        inputs[name] = path.read_bytes().replace(b"\r\n", b"\n")
    manifest = {
        "schema": "leadflow.offline.release.v1",
        "version": VERSION,
        "contents": {name: sha256(inputs[name]) for name in FILES},
        "purpose": "Synthetic portfolio demo. Local loopback only; no live credentials.",
    }
    payloads = dict(inputs)
    payloads["MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    ).encode("utf-8")
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, path = tempfile.mkstemp(prefix=".leadflow-", suffix=".zip", dir=destination.parent)
    os.close(handle)
    tmp = Path(path)
    try:
        with zipfile.ZipFile(tmp, "w", strict_timestamps=True) as archive:
            for name in sorted(payloads):
                archive.writestr(info(name), payloads[name], compresslevel=9)
        verify_release(tmp)
        os.replace(tmp, destination)
    finally:
        if tmp.exists():
            tmp.unlink()
    return {"archive": str(destination), "archive_sha256": sha256(destination.read_bytes()),
            "members": len(payloads), "source_checksums": manifest["contents"]}


def verify_release(path: Path) -> dict:
    """Verify CRC, immutable source allowlist, per-file checksums, and version."""
    with zipfile.ZipFile(path, "r") as archive:
        names = archive.namelist()
        expected = sorted((*FILES, "MANIFEST.json"))
        if names != expected or len(names) != len(set(names)):
            raise ValueError("Unsafe, missing, additional or disordered release entries")
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC integrity check failed")
        manifest = json.loads(archive.read("MANIFEST.json"))
        if (manifest.get("schema") != "leadflow.offline.release.v1"
                or manifest.get("version") != VERSION
                or set(manifest.get("contents", {})) != set(FILES)):
            raise ValueError("Release manifest mismatch")
        for name in FILES:
            if sha256(archive.read(name)) != manifest["contents"][name]:
                raise ValueError(f"Content digest mismatch: {name}")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build or verify an offline LeadFlow demo ZIP")
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / f"LeadFlow-offline-v{VERSION}.zip")
    parser.add_argument("--verify", type=Path, help="Verify an existing release instead of building")
    args = parser.parse_args()
    if args.verify:
        manifest = verify_release(args.verify)
        print(json.dumps({"verified": True, "version": manifest["version"]}))
    else:
        print(json.dumps(build_release(args.out), sort_keys=True))


if __name__ == "__main__":
    main()
