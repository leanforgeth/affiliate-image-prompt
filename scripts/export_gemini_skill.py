#!/usr/bin/env python3
"""Build or verify a clean deterministic Gemini Skills .zip archive for affiliate-image-prompt.

Places SKILL.md at the zip root alongside references/*.md, with fixed timestamps,
normalized relative link verification, <= 100 MB ceiling, and zero scripts/, __pycache__,
or dotfiles.
"""

from __future__ import annotations

import argparse
import hashlib
import io
from pathlib import Path
import posixpath
import re
import zipfile

ROOT = Path(__file__).resolve().parent.parent
SKILL_NAME = "affiliate-image-prompt"
SKILL_DIR = ROOT / "skills" / SKILL_NAME
DEFAULT_OUT = ROOT / "dist" / f"{SKILL_NAME}-gemini-skill.zip"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
MAX_ZIP_BYTES = 100 * 1024 * 1024


def collect_entries() -> list[tuple[str, Path]]:
    entries: list[tuple[str, Path]] = [("SKILL.md", SKILL_DIR / "SKILL.md")]
    ref_dir = SKILL_DIR / "references"
    for ref in sorted(ref_dir.glob("*.md")):
        entries.append((f"references/{ref.name}", ref))
    return entries


def build_zip_bytes() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, src in collect_entries():
            info = zipfile.ZipInfo(arcname, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, src.read_bytes())
    return buf.getvalue()


def verify_zip_bytes(data: bytes) -> dict[str, object]:
    if len(data) > MAX_ZIP_BYTES:
        raise SystemExit(f"Gemini zip exceeds 100 MB limit: {len(data)} bytes")

    expected_names = [arc for arc, _ in collect_entries()]
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        names = zf.namelist()
        if names != expected_names:
            raise SystemExit(f"Unexpected zip entries: {names} != {expected_names}")
        for name in names:
            if "__pycache__" in name or name.endswith(".pyc") or Path(name).name.startswith("."):
                raise SystemExit(f"Disallowed file inside Gemini zip: {name}")

        name_set = set(names)
        for name in names:
            text = zf.read(name).decode("utf-8")
            base = posixpath.dirname(name)
            for raw_target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                if raw_target.startswith(("http://", "https://", "#")):
                    continue
                target = raw_target.split("#", 1)[0].strip()
                if not target:
                    continue
                joined = posixpath.join(base, target) if base else target
                resolved = posixpath.normpath(joined)
                if resolved.startswith("../") or resolved == ".." or resolved not in name_set:
                    raise SystemExit(
                        f"Broken relative link in Gemini zip ({name}): {raw_target} -> {resolved}"
                    )

    second_run = build_zip_bytes()
    sha1 = hashlib.sha256(data).hexdigest()
    sha2 = hashlib.sha256(second_run).hexdigest()
    if sha1 != sha2:
        raise SystemExit(f"Non-deterministic Gemini zip build: {sha1} != {sha2}")

    return {"entries": expected_names, "bytes": len(data), "sha256": sha1}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    data = build_zip_bytes()
    summary = verify_zip_bytes(data)

    if args.check:
        print(
            f"Gemini Skills zip check OK: {len(summary['entries'])} files, "
            f"{summary['bytes']} bytes, sha256={summary['sha256'][:12]}..."
        )
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    print(
        f"Wrote {args.output}: {len(summary['entries'])} files, "
        f"{summary['bytes']} bytes, sha256={summary['sha256'][:12]}..."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
