#!/usr/bin/env python3
"""Assemble the public files for one signed Linux release, without any signing key."""
import argparse
import hashlib
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
KEY_SHA256 = "526d046a6a3aeaa0b941f50b76fa3112274544527edeb7a701f6b1054ad435c3"
CPUS = ("x86_64", "aarch64")
SITE = "https://linux.garrettstimpson.ca/"
MAX_ASSET = 25 * 1024 * 1024


def check(condition, detail):
    if not condition:
        raise SystemExit(f"Invalid feed input: {detail}")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_live(out, published):
    """Compare HTTPS responses with the expected bytes, including every Flatpak object."""
    from http.client import HTTPSConnection, HTTPException
    from time import sleep
    from urllib.parse import quote, urlsplit

    connection = HTTPSConnection(urlsplit(SITE).hostname, timeout=40)
    names = sorted(published - {"_headers"})
    total = 0
    try:
        for name in names:
            target = out / name
            request_path = "/" if name == "index.html" else "/" + quote(name)
            for attempt in range(3):
                try:
                    connection.request("GET", request_path, headers={"Accept-Encoding": "identity"})
                    response = connection.getresponse()
                    if response.status in {429, 502, 503, 504}:
                        raise HTTPException(f"HTTP {response.status} for {name}")
                    check(response.status == 200, f"HTTP {response.status} for {name}")
                    data = response.read(MAX_ASSET + 1)
                    check(hashlib.sha256(data).hexdigest() == digest(target), name)
                    total += len(data)
                    break
                except (OSError, HTTPException):
                    connection.close()
                    if attempt == 2:
                        raise
                    sleep(2 ** attempt)
            if "/objects/" not in name:
                print(f"Verified {request_path}", flush=True)
    finally:
        connection.close()
    print(f"PASS {len(names)} responses, {total} bytes and all SHA-256 digests at {SITE}")


def stage(version, packages, catalog, tmp, live):
    dest = ROOT / "public"
    check(live or not dest.exists(), "choose a fresh checkout or move the existing public directory first")
    out = tmp / "public"
    published = set()

    def put(name, stream, size):
        rel = PurePosixPath(name)
        check(str(rel) == name and not rel.is_absolute() and ".." not in rel.parts
              and "\\" not in name and ":" not in name, name)
        check(name not in published and 0 <= size <= MAX_ASSET, name)
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as dst:
            shutil.copyfileobj(stream, dst)
        check(target.stat().st_size == size, name)
        published.add(name)

    def copy(path, name):
        check(path.is_file() and not path.is_symlink(), path.name)
        with path.open("rb") as stream:
            put(name, stream, path.stat().st_size)

    tracked = subprocess.check_output(
        ["git", "-C", ROOT, "ls-files", "-z", "--", "site/*"], text=True
    )
    for name in tracked.rstrip("\0").split("\0"):
        check(name.startswith("site/"), name)
        copy(ROOT / name, name[5:])
    check("_headers" in published and "index.html" in published, "missing site files")
    key = out / "agent-garrett-linux.asc"
    check(digest(key) == KEY_SHA256, "release key")
    check(digest(out / "rpm/repodata/repomd.xml.key") == KEY_SHA256, "RPM release key")
    for ext in ("sources", "repo", "flatpakref", "flatpakrepo"):
        config = (out / f"agent-garrett.{ext}").read_text()
        check(SITE in config and "github.io/agent-garrett-linux/" not in config, ext)
    ring = tmp / "release.gpg"
    subprocess.run(["gpg", "--batch", "--dearmor", "--output", ring, key], check=True)

    def verify(*paths):
        subprocess.run(["gpgv", "--keyring", ring, *paths], check=True)

    verify(out / "apt/dists/stable/InRelease")
    rpm = out / "rpm/repodata/repomd.xml"
    verify(str(rpm) + ".asc", rpm)
    expected = {}
    for file in ("packages.sha256", *(f"arch-{cpu}.sha256" for cpu in CPUS)):
        for line in (ROOT / file).read_text().splitlines():
            sha, name = line.split()
            check(name not in expected, name)
            expected[name] = sha

    def package(name, directory):
        check(name in expected and digest(packages / name) == expected.pop(name), name)
        copy(packages / name, f"{directory}/{name}")

    for cpu, deb in zip(CPUS, ("amd64", "arm64")):
        package(f"agent-garrett_{version}_{deb}.deb", "apt/pool")
        package(f"agent-garrett-{version}-1.{cpu}.rpm", "rpm")
        arch = f"arch/{cpu}"
        pkg = f"agent-garrett-bin-{version}-1-{cpu}.pkg.tar.zst"
        package(pkg, arch)
        for name in ("agent-garrett.db", "agent-garrett.files", pkg):
            verify(out / arch / (name + ".sig"), out / arch / name)
    check(not expected, "unexpected packages")

    bundle = catalog / f"agent-garrett-flatpak-repository-{version}.tar"
    verify(str(bundle) + ".asc", bundle)
    with tarfile.open(bundle, "r:") as archive:
        for member in archive:
            check(member.isfile() and member.name.startswith("flatpak/"), member.name)
            with archive.extractfile(member) as stream:
                put(member.name, stream, member.size)
    for cpu in CPUS:
        ref = f"flatpak/refs/heads/app/io.github.gary23w.AgentGarrett/{cpu}/stable"
        commit = (out / ref).read_text().strip()
        check(re.fullmatch("[0-9a-f]{64}", commit), ref)
        for suffix in ("commit", "commitmeta"):
            check(f"flatpak/objects/{commit[:2]}/{commit[2:]}.{suffix}" in published, ref)
    check({"flatpak/summary", "flatpak/summary.sig"} <= published, "Flatpak summary")
    if live:
        verify_live(out, published)
        return
    out.rename(dest)
    print(f"Prepared {len(published) - 1} assets and the header rules for {version}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("packages", type=Path, help="Directory containing the six release packages")
    parser.add_argument("catalog", type=Path, help="Directory containing the signed Flatpak archive")
    parser.add_argument("--verify-live", action="store_true", help="Validate all public downloads")
    args = parser.parse_args()
    check(re.fullmatch(r"\d+\.\d+\.\d+", args.version), "release version")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".stage-") as directory:
        stage(args.version, args.packages, args.catalog, Path(directory), args.verify_live)
