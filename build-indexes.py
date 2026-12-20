"""Rebuild package indexes from four pinned Agent Garrett downloads before offline signing."""
from datetime import datetime, timezone
from email.utils import format_datetime
import gzip
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
source = Path(sys.argv[1]).resolve(strict=True)
site = root / "site"
dist = site / "apt/dists/stable"
rpm = site / "rpm"
version = "1.1.64"
revision = "1"
expected = dict(row.split()[::-1] for row in (root / "packages.sha256").read_text().splitlines())


def verify(name):
    path = source / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected[name]:
        raise ValueError(f"Unexpected artifact {name}")
    return path


def deb(arch):
    file = verify(f"agent-garrett_{version}_{arch}.deb")
    control = subprocess.check_output(["dpkg-deb", "-f", file], text=True)
    for line in ("Package: agent-garrett", f"Version: {version}", f"Architecture: {arch}"):
        if line not in control.splitlines():
            raise ValueError(line)
    body = (control.rstrip() + f"\nFilename: pool/{file.name}\nSize: {file.stat().st_size}\n"
            f"SHA256: {expected[file.name]}\n\n").encode()
    directory = dist / f"main/binary-{arch}"
    directory.mkdir(parents=True)
    (directory / "Packages").write_bytes(body)
    (directory / "Packages.gz").write_bytes(gzip.compress(body, mtime=0))


def apt_release():
    date = format_datetime(datetime.now(timezone.utc), usegmt=True)
    lines = ["Origin: Agent Garrett", "Label: Agent Garrett", "Suite: stable", "Codename: stable",
             "Architectures: amd64 arm64", "Components: main", f"Date: {date}", "SHA256:"]
    for arch in ("amd64", "arm64"):
        deb(arch)
        for file in ("Packages", "Packages.gz"):
            path = f"main/binary-{arch}/{file}"
            data = (dist / path).read_bytes()
            lines.append(f" {hashlib.sha256(data).hexdigest()} {len(data)} {path}")
    (dist / "Release").write_text("\n".join(lines) + "\n", encoding="ascii")


def rpm_release():
    with tempfile.TemporaryDirectory(prefix="garrett-rpms-") as temp:
        work = Path(temp)
        names = [f"agent-garrett-{version}-{revision}.{cpu}.rpm" for cpu in ("x86_64", "aarch64")]
        for name in names:
            shutil.copyfile(verify(name), work / name)
        (work / "packages.txt").write_text("\n".join(names) + "\n")
        rpm.mkdir(parents=True)
        subprocess.run(["createrepo_c", "--no-database", "--checksum", "sha256", "--workers", "1",
                        "--pkglist", work / "packages.txt", "--outputdir", rpm, work], check=True)
    repo = ET.parse(rpm / "repodata/repomd.xml")
    primary = repo.find("./{*}data[@type='primary']/{*}location").attrib["href"]
    index = ET.fromstring(gzip.decompress((rpm / primary).read_bytes()))
    entries = {p.find("{*}location").attrib["href"]: p.find("{*}checksum").text
               for p in index.findall("{*}package")}
    if entries != {name: expected[name] for name in names}:
        raise ValueError("Generated RPM repository does not match verified binaries")


if dist.exists() or rpm.exists():
    raise SystemExit("Use a fresh staging directory for each release")
apt_release()
rpm_release()
