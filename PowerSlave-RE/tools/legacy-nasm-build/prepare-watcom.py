from hashlib import file_digest
from pathlib import Path, PurePosixPath
from shutil import copyfileobj
from zipfile import ZipFile


root = Path(__file__).resolve().parent
archive = root.parent / "word-prefix-backend" / "open-watcom-2_0-c-win-x64.exe"
with archive.open("rb") as source:
    actual_hash = file_digest(source, "sha256").hexdigest()
expected_hash = "d4e496c593ef2acbc54d1eaeb31b31d9c62f86e39a09e61ada411ef34feaa01a"
if actual_hash != expected_hash:
    raise SystemExit(f"Open Watcom installer mismatch {actual_hash}")

members = {
    "binnt64/wcc386.exe", "binnt64/wcc38601.int",
    "binnt64/wccd386.dll", "binnt64/wlinkd.dll",
    "binnt64/wlink.exe", "binnt64/wlink.lnk", "license.txt",
}
with ZipFile(archive) as source:
    for member in source.infolist():
        path = PurePosixPath(member.filename)
        if member.is_dir() or path.is_absolute() or ".." in path.parts:
            continue
        if member.filename not in members and path.parts[0] not in {"h", "lib386"}:
            continue
        target = root / "watcom" / Path(*path.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with source.open(member) as data, target.open("wb") as output:
            copyfileobj(data, output)
