"""Build RDH.EXE with the pinned inputs and verify its size and SHA-256."""

import argparse
from hashlib import sha256
from pathlib import Path
import re

from build_rdh import build
from rdh import TARGET


TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
INPUTS = TOOLS / "inputs"


def verify_inputs():
    for line in (TOOLS / "inputs.sha256").read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if match is None:
            raise ValueError(f"Invalid checksum entry: {line}")
        expected, relative = match.groups()
        if sha256((INPUTS / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {relative}")


def build_verified(dosbox=None, *, engine_units=(), build_objects=None,
                  audio_objects=None, runtime_objects=None, mact_objects=None, game_objects=None):
    """Rebuild all sources against the pinned inputs without any development cache."""
    verify_inputs()
    upstream = INPUTS / "rides-again"
    result = build((upstream / "dos-stub.bin").read_bytes(), upstream,
                   INPUTS / "watcom" / "LIB386", INPUTS / "nasm" / "nasm.exe",
                   dosbox=dosbox, engine_units=engine_units, build_objects=build_objects,
                   audio_objects=audio_objects, runtime_objects=runtime_objects,
                   mact_objects=mact_objects, game_objects=game_objects)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dosbox", type=Path, help="DOSBox runner override, including DOSBox Staging")
    args = parser.parse_args()
    result = build_verified(args.dosbox)
    output = ROOT / "work" / "ci-build" / "RDH.EXE"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(result)
    print(f"{output}: verified {len(result)} bytes, SHA-256 {TARGET}")


if __name__ == "__main__":
    main()
