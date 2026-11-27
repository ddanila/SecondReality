"""Install the checksum-pinned upstream Open Watcom protected-mode toolchain."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import tarfile
import tempfile
from urllib.request import urlopen

from build import watcom_host_directory

URL = "https://github.com/open-watcom/open-watcom-v2/releases/download/2026-11-01-Build/ow-snapshot.tar.xz"
SHA256 = "89e90b7544cf3ea4a38124ec4c104a5027f31101405d7115c3f833daa465bb48"


def verify(path):
    with path.open("rb") as archive:
        if hashlib.file_digest(archive, "sha256").hexdigest() != SHA256:
            raise SystemExit(f"Open Watcom checksum mismatch: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Use a previously downloaded pinned archive")
    args = parser.parse_args()
    archive = args.archive
    if archive is None:
        cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
        archive = cache / "open-watcom" / SHA256 / "ow-snapshot.tar.xz"
        if not archive.exists():
            archive.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=archive.parent) as stage:
                download = Path(stage) / "download"
                with urlopen(URL, timeout=120) as source, download.open("wb") as output:
                    shutil.copyfileobj(source, output)
                verify(download)
                download.replace(archive)
    verify(archive)
    destination = Path(__file__).resolve().parent / "build/toolchain/watcom"
    destination.mkdir(parents=True, exist_ok=True)
    host = watcom_host_directory()
    with tarfile.open(archive, "r|xz") as package:
        for member in package:
            name = Path(member.name)
            if name.is_absolute() or ".." in name.parts:
                raise ValueError("Unsafe archive path")
            if name.parts and (name.parts[0] in (host, "lib386", "h") or
                               str(name) == "binw/dos32a.exe"):
                if member.isfile() or member.isdir():
                    package.extract(member, destination, filter="data")
    for name in (f"{host}/wcc386", "binw/dos32a.exe", "h/stdio.h", "lib386/dos/clib3r.lib"):
        if not (destination / name).is_file():
            raise SystemExit(f"Incomplete toolchain: {name}")
    print(destination)


if __name__ == "__main__":
    main()
