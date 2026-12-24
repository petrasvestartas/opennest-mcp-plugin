#!/usr/bin/env python3
"""Raise the pinned packages of both plugins to the newest release. Needs uv and Python 3.12, no other packages.

  python tools/update.py          newest opennest-mcp and the newest compas_nest it allows
  python tools/update.py --all    all other packages of the lock file as well
  python tools/update.py --check  change nothing: do all files name the same versions, are there wheels, is every file small enough?

The plugins have a version of their own. It rises with every change and is never below the version of the server.
"""

import json
import re
import subprocess
import sys
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAUDE = ROOT / "claude"
LOCK = CLAUDE / "uv.lock"
PROJECT = CLAUDE / "pyproject.toml"
MANIFESTS = [CLAUDE / ".claude-plugin/plugin.json", ROOT / "antigravity/plugin.json"]
CONFIG = ROOT / "antigravity/mcp_config.json"
SERVER, SOLVERS = "opennest-mcp", "compas-nest"
MAX_BYTES = 256 * 1024  # the store reads no larger text file
PLATFORMS = ["x86_64-unknown-linux-gnu", "x86_64-pc-windows-msvc", "aarch64-apple-darwin", "x86_64-apple-darwin"]
PYTHONS = ["3.12", "3.13", "3.14"]


def uv(*args: str) -> str:
    done = subprocess.run(["uv", *args], cwd=CLAUDE, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"uv {' '.join(args)}\n{done.stderr}")
    return done.stdout


def number(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        sys.exit(f"Not a version of the form 1.2.3: {version}")
    return tuple(map(int, version.split(".")))


def locked() -> dict[str, str]:
    """Name and version of every package. A package can have two, one of them for a single platform."""
    found: dict[str, set[str]] = {}
    for package in tomllib.loads(LOCK.read_text())["package"]:
        found.setdefault(package["name"], set()).add(package["version"])
    return {name: ", ".join(sorted(versions)) for name, versions in found.items()}


def pinned() -> str:
    return re.search(rf'"{SERVER}==([^"]+)"', PROJECT.read_text())[1]


def replace(path: Path, pattern: str, new: str) -> None:
    text, count = re.subn(pattern, new, path.read_text(encoding="utf-8"), flags=re.M)
    if not count:
        sys.exit(f"{path.relative_to(ROOT)}: found no {pattern}")
    path.write_text(text, encoding="utf-8", newline="\n")


def texts() -> list[Path]:
    """All files that name a pinned package, apart from the lock file."""
    return [p for p in sorted(ROOT.glob("[ac]*/**/*")) if p.suffix in (".md", ".json", ".toml") and re.search(rf"({SERVER}|{SOLVERS})==", p.read_text(encoding="utf-8"))]


def update(everything: bool) -> None:
    before, plugin = locked(), json.loads(MANIFESTS[0].read_text())["version"]
    with urllib.request.urlopen(f"https://pypi.org/pypi/{SERVER}/json", timeout=60) as answer:
        newest = json.load(answer)["info"]["version"]
    server = max(newest, pinned(), key=number)
    old = {p: p.read_bytes() for p in [LOCK, PROJECT]}
    replace(PROJECT, rf"{SERVER}==[\d.]+", f"{SERVER}=={server}")
    upgrade = ["--upgrade"] if everything else ["--upgrade-package", SERVER, "--upgrade-package", SOLVERS]
    uv("lock", "--no-config", "--refresh", *upgrade)
    after = locked()
    changes = [f"{n} {before.get(n, 'new')} -> {after.get(n, 'removed')}" for n in sorted(before | after) if before.get(n) != after.get(n)]
    if not changes:
        for path, data in old.items():
            path.write_bytes(data)
        print("Everything is up to date.")
        return
    major, minor, patch = number(plugin)
    version = max(f"{major}.{minor}.{patch + 1}", server, key=number)
    replace(PROJECT, r'^version = "[^"]+"', f'version = "{version}"')
    for path in MANIFESTS:
        replace(path, r'^  "version": "[^"]+"', f'  "version": "{version}"')
    for path in texts():
        for name in (SERVER, SOLVERS):
            if f"{name}==" in path.read_text(encoding="utf-8"):
                replace(path, rf"{name}==[\d.]+", f"{name}=={after[name]}")
    uv("lock", "--no-config")
    print(f"Plugins {version}: {SERVER} {server}, compas_nest {after[SOLVERS]}\n\n" + "\n".join(changes))


def check() -> None:
    errors = []
    versions, plugin = locked(), json.loads(MANIFESTS[0].read_text())["version"]
    for path, found in [(p, json.loads(p.read_text())["version"]) for p in MANIFESTS] + [
        (PROJECT, tomllib.loads(PROJECT.read_text())["project"]["version"]),
        (LOCK, versions["opennest-plugin"]),
    ]:
        if found != plugin:
            errors.append(f"{path.relative_to(ROOT)}: plugin version {found}, not {plugin}")
    if number(plugin) < number(versions[SERVER]):
        errors.append(f"plugin version {plugin} is below the server {versions[SERVER]}")
    for path in texts():
        for name, found in re.findall(rf"({SERVER}|{SOLVERS})==([\w.]*\w)", path.read_text(encoding="utf-8")):
            if found != versions[name]:
                errors.append(f"{path.relative_to(ROOT)}: {name} {found}, but {versions[name]} in uv.lock")
    if {f"{SERVER}=={versions[SERVER]}", f"{SOLVERS}=={versions[SOLVERS]}"} - set(json.loads(CONFIG.read_text())["mcpServers"]["opennest"]["args"]):
        errors.append(f"{CONFIG.relative_to(ROOT)}: does not pin server and solvers")
    for path in ROOT.glob("[ac]*/**/*"):
        if path.is_file() and path.suffix != ".png" and path.stat().st_size >= MAX_BYTES:
            errors.append(f"{path.relative_to(ROOT)}: {path.stat().st_size} bytes, the limit is {MAX_BYTES}")
    for package in tomllib.loads(LOCK.read_text())["package"]:
        if package["source"] != {"virtual": "."} and (package["source"] != {"registry": "https://pypi.org/simple"} or not package.get("wheels")):
            errors.append(f"uv.lock: {package['name']} has no wheel from PyPI")
    if errors:
        sys.exit("\n".join(errors))
    uv("lock", "--check", "--no-config")
    pins = CLAUDE.parent / ".pins.txt"
    pins.write_text(uv("export", "--frozen", "--no-config", "--no-hashes", "--no-dev", "--no-emit-project"))
    try:
        for platform in PLATFORMS:
            for python in PYTHONS:
                uv("pip", "compile", "-q", "--no-config", "--only-binary", ":all:", "--python-platform", platform, "--python-version", python, str(pins))
    finally:
        pins.unlink()
    print(f"Plugins {plugin}: {SERVER} {versions[SERVER]}, compas_nest {versions[SOLVERS]}. All files agree, wheels for {len(PLATFORMS)} platforms and Python {', '.join(PYTHONS)}.")


if __name__ == "__main__":
    options = sys.argv[1:]
    if options == ["--check"]:
        check()
    elif options in ([], ["--all"]):
        update(bool(options))
        check()
    else:
        sys.exit(__doc__)
