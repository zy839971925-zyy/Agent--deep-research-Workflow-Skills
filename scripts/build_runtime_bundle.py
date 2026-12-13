#!/usr/bin/env python3
"""Build the small, deterministic runtime sibling of the full Portable ZIP.

Run before skills/reasoning-workflow/scripts/build_distribution.py so the
existing distribution checksum step sees this ZIP too. No installation.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import posixpath
import re
import stat
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
NAME = "reasoning-workflow"
PACKAGE = ROOT / "skills" / NAME
# Conservative ceilings: check both extracted bytes and archive bytes.
MAX_FILES, MAX_BYTES = 100, 2 * 1024 * 1024
STATIC = ("SKILL.md", "LICENSE.txt", "UPGRADE.md", "routing-index.json",
          "agents/openai.yaml", "assets/icon.svg", "scripts/requirements.txt")
PATTERNS = ("references/*.md", "families/*.md", "schemas/*.json", "scripts/*.py")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_paths(files):
    """Check index paths and local inline links in the project's Markdown dialect."""
    index = json.loads(files["routing-index.json"])
    for ref in index["references"]:
        if ref["path"] not in files:
            raise ValueError("missing routed resource: " + ref["path"])
    for family in index["families"]:
        if f"families/{family['id']}.md" not in files:
            raise ValueError("missing family: " + family["id"])
    for name, data in files.items():
        if not name.endswith(".md"):
            continue
        for link in re.findall(r"\]\(\s*<?([^\s)>]+)", data.decode("utf-8")):
            uri = urlsplit(link)
            if uri.scheme or uri.netloc or not uri.path:
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(uri.path)))
            if target not in files:
                raise ValueError(f"missing runtime link: {name} -> {link}")


def collect(package):
    if package.is_symlink():
        raise ValueError("symlink package")
    inputs = {package / n for n in (*STATIC, "RELEASE.json")}
    for spec in PATTERNS:
        if (package / spec.split("/")[0]).is_symlink():
            raise ValueError("symlink resource folder")
        inputs.update(package.glob(spec))
    files, seen = {}, set()
    for path in sorted(inputs):
        name = path.relative_to(package).as_posix()
        if name == "scripts/build_distribution.py":
            continue
        if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
            raise ValueError("missing or unsafe input: " + name)
        if not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]*", s) for s in name.split("/")):
            raise ValueError("nonportable runtime filename: " + name)
        if name.casefold() in seen:
            raise ValueError("case collision: " + name)
        seen.add(name.casefold())
        if path.stat().st_size > MAX_BYTES:
            raise ValueError("oversize runtime file: " + name)
        files[name] = path.read_bytes()
    meta = json.loads(files["RELEASE.json"])
    version = meta["version"]
    if (meta["name"] != NAME or meta["model_entry"] != "SKILL.md"
            or not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", version)
            or version not in files["SKILL.md"].decode("utf-8")):
        raise ValueError("release and entry disagree")
    # Do not advertise tests or release notes that only ship in full Portable.
    meta.pop("test_entry", None)
    meta.update(distribution_variant="runtime", integration_notes="RUNTIME.md",
                source_release_sha256=digest(files["RELEASE.json"]))
    files["RELEASE.json"] = (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode()
    files["RUNTIME.md"] = (
        f"# Reasoning Workflow {version}: runtime files\n\n"
        "Use the complete extracted folder as one skill. "
        "It has the same instructions, references, schemas and runtime helpers as Portable. "
        "The repository and full Portable distribution retain the tests, evaluation fixtures, "
        "release documentation and distribution builder. "
        "See [host setup](references/harness-profiles.md) and [migration](UPGRADE.md).\n"
    ).encode()
    check_paths(files)
    files["SHA256SUMS"] = "".join(
        f"{digest(files[name])}  {name}\n" for name in sorted(files)
    ).encode()
    if len(files) > MAX_FILES or sum(map(len, files.values())) > MAX_BYTES:
        raise ValueError("runtime exceeds file or byte limit")
    return version, files


def archive(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{NAME}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            z.writestr(info, files[name])
    if out.tell() > MAX_BYTES:
        raise ValueError("runtime ZIP exceeds byte limit")
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check existing ZIP without writing")
    args = parser.parse_args()
    version, files = collect(PACKAGE)
    data = archive(files)
    target = ROOT / "dist" / f"{NAME}-runtime-{version}.zip"
    if target.is_symlink() or target.parent.is_symlink():
        raise ValueError("unsafe output location")
    if args.check:
        if not target.is_file() or target.read_bytes() != data:
            raise ValueError("runtime ZIP missing or out of date")
    else:
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(data)
    print(json.dumps({"version": version, "archive": target.relative_to(ROOT).as_posix(),
                      "files": len(files), "unpacked_bytes": sum(map(len, files.values())),
                      "archive_bytes": len(data), "sha256": digest(data)}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"runtime bundle: {error}")
