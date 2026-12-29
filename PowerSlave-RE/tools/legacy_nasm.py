"""Select the source-built NASM encoder for Watcom legacy prefix ordering."""
from hashlib import sha256
import os
from pathlib import Path

INPUTS = Path(__file__).resolve().parent / "inputs"

def select_legacy_nasm():
    override = os.environ.get("POWERSLAVE_NASM_LEGACY")
    if override:
        return str(Path(override).resolve())
    if os.name != "nt":
        raise RuntimeError("Set POWERSLAVE_NASM_LEGACY to a source-built prefix-order NASM; see docs/LEGACY-NASM.md")
    entries = {}
    for line in (INPUTS / "nasm-legacy.sha256").read_text(encoding="ascii").splitlines():
        expected, name = line.split("  ",1)
        if name in entries:
            raise ValueError("Duplicate legacy NASM input")
        entries[name] = expected
    if set(entries) != {"LICENSE","nasm.exe"}:
        raise ValueError("Incomplete legacy NASM input inventory")
    for name, expected in entries.items():
        if sha256((INPUTS / "nasm-legacy" / name).read_bytes()).hexdigest() != expected:
            raise ValueError("Legacy NASM input failed SHA-256 verification")
    return str((INPUTS / "nasm-legacy/nasm.exe").resolve())
