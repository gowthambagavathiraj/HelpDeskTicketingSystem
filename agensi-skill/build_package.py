#!/usr/bin/env python3
"""
Validates the QueryQuest Agensi skill folder and builds the upload-ready ZIP archive
with SKILL.md at the archive root.
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILL_DIR = ROOT / "queryquest-campus-helpdesk"
ZIP_PATH = ROOT / "queryquest-campus-helpdesk.zip"

MAX_ZIP_BYTES = 50 * 1024 * 1024  # 50 MB Agensi limit
MAX_FILES = 1000
BLOCKED_EXTENSIONS = {".exe", ".dll", ".so", ".dylib", ".jar", ".class", ".pyc", ".pyo", ".bin"}
BLOCKED_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}
SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    re.compile(r"gsk_[0-9A-Za-z]{20,}"),
    re.compile(r"sk-[0-9A-Za-z]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def parse_frontmatter(skill_md: Path) -> dict[str, str]:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        raise ValueError("SKILL.md frontmatter is not closed with '---'")
    fm_block = parts[1]
    data: dict[str, str] = {}
    for line in fm_block.splitlines():
        if not line.strip() or line.startswith(" ") or line.startswith("#"):
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def validate_skill() -> list[Path]:
    skill_md = SKILL_DIR / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"Missing required file: {skill_md}")

    fm = parse_frontmatter(skill_md)
    name = fm.get("name", "")
    description = fm.get("description", "")

    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        raise ValueError(f"Invalid frontmatter 'name': {name!r}")
    if name != SKILL_DIR.name:
        raise ValueError(f"Frontmatter name {name!r} must match directory {SKILL_DIR.name!r}")
    if not description or len(description) > 1024:
        raise ValueError(f"Invalid frontmatter 'description' length: {len(description)}")

    files: list[Path] = []
    for path in sorted(SKILL_DIR.rglob("*")):
        if any(part in BLOCKED_DIRS for part in path.parts):
            continue
        if path.is_file():
            if path.suffix.lower() in BLOCKED_EXTENSIONS:
                raise ValueError(f"Blocked binary/compiled file found: {path}")
            content = path.read_text(encoding="utf-8")
            for pattern in SECRET_PATTERNS:
                if pattern.search(content):
                    raise ValueError(f"Potential secret detected in {path}")
            files.append(path)

    if len(files) >= MAX_FILES:
        raise ValueError(f"Too many files ({len(files)} >= {MAX_FILES})")
    return files


def build_zip(files: list[Path]) -> int:
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in files:
            arcname = file_path.relative_to(SKILL_DIR).as_posix()
            zf.write(file_path, arcname=arcname)

    size = ZIP_PATH.stat().st_size
    if size > MAX_ZIP_BYTES:
        raise ValueError(f"ZIP exceeds 50 MB limit: {size} bytes")
    return size


def main() -> int:
    files = validate_skill()
    size = build_zip(files)
    print(f"Validated {len(files)} files.")
    print(f"Built {ZIP_PATH} ({size} bytes).")
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        for info in zf.infolist():
            print(f"  - {info.filename} ({info.file_size} bytes)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
