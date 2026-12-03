#!/usr/bin/env python3
"""Prepare the public static app and complete source archive without network access."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
WHEEL = f"r7_pqc-{VERSION}-py3-none-any.whl"
SDIST = f"r7_pqc-{VERSION}.tar.gz"
SOURCE = "R7_PQC_Source.zip"
ALLOWED_DIRS = {"docs", "examples", "policy", "release", "scripts", "src", "tests", "web"}
ALLOWED_ROOT_FILES = {"README.md", "pyproject.toml", "MANIFEST.in", ".gitignore", "LICENSE", "NOTICE"}


def source_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(ROOT)
        if any(p in {"__pycache__", "node_modules", "downloads"} or p.endswith(".egg-info") for p in rel.parts):
            continue
        if path.suffix in {".pyc", ".pyo"}:
            continue
        if rel.parts[0] in ALLOWED_DIRS or str(rel) in ALLOWED_ROOT_FILES or str(rel) in {f"dist/{WHEEL}", f"dist/{SDIST}"}:
            yield path, rel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-output", type=Path, help="Also copy the complete static application to this directory.")
    args = parser.parse_args()
    policy = json.loads((ROOT / "policy/policy.json").read_text(encoding="utf-8"))
    packaged = json.loads((ROOT / "src/r7_pqc/data/policy.json").read_text(encoding="utf-8"))
    if policy != packaged:
        parser.error("Canonical and packaged policies differ; reconcile them before preparing a release.")
    (ROOT / "web/policy.js").write_text("/* Generated from policy/policy.json. */\nwindow.R7_POLICY = " + json.dumps(policy, ensure_ascii=True, indent=2) + ";\n", encoding="utf-8")
    required = [ROOT / "docs/R7_PQC_Runbook.pdf", ROOT / "dist" / WHEEL, ROOT / "dist" / SDIST]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.is_file()]
    if missing:
        parser.error("Build required artifacts first: " + ", ".join(missing))
    archive_path = ROOT / "dist" / SOURCE
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, rel in source_files():
            entry = zipfile.ZipInfo("r7-pqc/" + rel.as_posix(), date_time=(2026, 12, 3, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, path.read_bytes())
    downloads = ROOT / "web/downloads"
    downloads.mkdir(exist_ok=True)
    for path in [*required, archive_path]:
        shutil.copy2(path, downloads / path.name)
    sums = "".join(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name + "\n" for path in sorted([*required, archive_path], key=lambda p: p.name))
    (downloads / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    if args.site_output:
        destination = args.site_output.resolve()
        web = (ROOT / "web").resolve()
        if destination == ROOT or destination == web or ROOT in destination.parents:
            parser.error("Use a site output directory outside the source project.")
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copytree(web, destination, dirs_exist_ok=True)
    print(json.dumps({"source_archive": str(archive_path), "downloads": str(downloads), "site_output": str(args.site_output) if args.site_output else None}, indent=2))


if __name__ == "__main__":
    main()
