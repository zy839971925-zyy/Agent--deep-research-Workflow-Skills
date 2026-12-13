#!/usr/bin/env python3
"""Archive the staged source tree deterministically. Never reads ignored files or Git config."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="ZIP path outside the source checkout")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) or args.output.is_symlink():
        raise SystemExit("output must be outside the checkout and not a symlink")
    if git("ls-files", "--unmerged"):
        raise SystemExit("source index contains unresolved merge stages")
    if subprocess.run(["git", "-C", str(ROOT), "diff", "--quiet"], check=False).returncode:
        raise SystemExit("unstaged changes: stage the exact public snapshot first")
    if git("ls-files", "--others", "--exclude-standard").strip():
        raise SystemExit("untracked files: remove or explicitly stage before packaging")
    stage = git("ls-files", "--stage", "-z").rstrip(b"\x00").split(b"\x00")
    entries = []
    for item in stage:
        meta, name = item.decode("utf-8").split("\t", 1)
        mode, oid, _ = meta.split()
        path = PurePosixPath(name)
        if (mode not in ("100644", "100755") or path.is_absolute() or ".." in path.parts
                or any(s in {".git", ".env", "__pycache__", "node_modules"} for s in path.parts)):
            raise SystemExit(f"unsafe source type or path: {name}")
        if any(ord(ch) < 32 or ch == "\\" for ch in name):
            raise SystemExit(f"nonportable source name: {name!r}")
        entries.append((name, oid, int(mode, 8)))
    if len({n.casefold() for n, _, _ in entries}) != len(entries):
        raise SystemExit("case-insensitive name collision")
    blobs = {}
    for name, oid, _ in entries:
        data = git("cat-file", "blob", oid)
        if len(data) > 20 * 1024 * 1024:
            raise SystemExit(f"unexpectedly large public source object: {name}")
        blobs[name] = data
    release = json.loads(blobs["skills/reasoning-workflow/RELEASE.json"])
    version = release["version"]
    if not all(x.isdecimal() for x in version.split(".")) or len(version.split(".")) != 3:
        raise SystemExit("invalid release version")
    top = f"Reasoning-Workflow-{version}"
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, _, mode in sorted(entries):
            info = zipfile.ZipInfo(f"{top}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | (mode & 0o777)) << 16
            z.writestr(info, blobs[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None or len(z.infolist()) != len(entries):
            output.unlink()
            raise SystemExit("ZIP integrity or index parity failure")
    print(json.dumps({"version":version,"files":len(entries),"size":output.stat().st_size,
                      "sha256":hashlib.sha256(output.read_bytes()).hexdigest()},indent=2))

if __name__ == "__main__":
    main()
