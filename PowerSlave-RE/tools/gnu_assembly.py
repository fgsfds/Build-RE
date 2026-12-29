"""Assemble symbolic GNU Intel source with explicit legacy encoding selectors.

Only freshly assembled objects are linked/extracted. Historical game binaries
are neither inputs nor a source of instruction bytes in this path.
"""
import hashlib
import os
from pathlib import Path
import re
import subprocess

from midi_pitch import gas_source
from map_menu_data import gas_source as map_menu_source

INPUTS = Path(__file__).resolve().parent / "inputs"
PROGRAMS = ("as", "ld", "objcopy", "nm")


def select_tools():
    override = os.environ.get("POWERSLAVE_GNU_BIN")
    if override:
        base = Path(override)
    elif os.name == "nt":
        base = INPUTS / "gnu" / "bin"
        for line in (INPUTS / "gnu.sha256").read_text(encoding="ascii").splitlines():
            expected, relative = line.split("  ", 1)
            if hashlib.sha256((INPUTS / "gnu" / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Bundled GNU assembler input failed SHA-256 verification: {relative}")
    else:
        return dict(zip(PROGRAMS, PROGRAMS))
    suffix = ".exe" if os.name == "nt" else ""
    return {name: str((base / (name + suffix)).resolve()) for name in PROGRAMS}


def module_bounds(symbol_listing, origin):
    symbols = {}
    for line in symbol_listing.splitlines():
        fields = line.split()
        if fields and fields[0] in ("ps_module_start", "ps_module_end"):
            if len(fields) < 3 or fields[0] in symbols or fields[1].upper() != "T":
                raise ValueError("Invalid or duplicate GNU module boundary symbol")
            symbols[fields[0]] = int(fields[2], 16)
    if symbols.get("ps_module_start") != origin or symbols.get("ps_module_end", origin) <= origin:
        raise ValueError("GNU module boundaries do not match the requested code origin")
    return symbols["ps_module_end"] - origin


def assemble_gnu(source, scratch, bindings, *, tools=None):
    if tools is None:
        tools = select_tools()
    origin = bindings["CODE_ORG"]
    if not 0 <= origin < 2**32:
        raise ValueError("Invalid GNU code origin")
    definitions = []
    for name, value in bindings.items():
        if not re.fullmatch(r"[A-Za-z_.$][A-Za-z0-9_.$]*", name) or not isinstance(value, int):
            raise ValueError("Invalid symbolic GNU binding")
        definitions.append(f".equ {name}, {value}")
    bound = scratch / "gnu-module.s"
    source_text = source.read_text(encoding="ascii")
    if '.include "midi_pitch.generated.inc"' in source_text:
        (scratch / "midi_pitch.generated.inc").write_text(gas_source(), encoding="ascii")
    if '.include "map_menu.generated.inc"' in source_text:
        (scratch / "map_menu.generated.inc").write_text(map_menu_source(), encoding="ascii")
    bound.write_text("\n".join(definitions) + "\n" + source_text, encoding="ascii")
    obj, linked, binary = (scratch / name for name in ("gnu-module.o", "gnu-module.linked", "gnu-module.bin"))
    script = scratch / "gnu-module.ld"
    # COFF input sections default to four-byte alignment. SUBALIGN preserves
    # the DOS routine's exact start even when that address is not aligned.
    script.write_text(
        f"SECTIONS {{ .text {origin} : SUBALIGN(1) {{ *(.text) }} "
        "/DISCARD/ : { *(.data) *(.bss) *(.rdata*) *(.idata*) } }\n", encoding="ascii")
    subprocess.run([tools["as"], "--32", "-I", str(scratch), "-o", str(obj), str(bound)], check=True)
    target = ["-m", "i386pe", "--image-base=0", "--section-alignment=1", "--file-alignment=1"] if os.name == "nt" else ["-m", "elf_i386"]
    subprocess.run([tools["ld"], *target, "-T", str(script), "--entry=ps_module_start",
                    "-o", str(linked), str(obj)], check=True)
    listing = subprocess.check_output([tools["nm"], "-P", "--defined-only", str(linked)], text=True)
    size = module_bounds(listing, origin)
    subprocess.run([tools["objcopy"], "-O", "binary", "-j", ".text", str(linked), str(binary)], check=True)
    code = binary.read_bytes()
    if len(code) < size:
        raise ValueError("GNU module extends beyond its generated text section")
    # The end symbol is emitted by source, so assembler-added section tail
    # alignment is excluded without consulting an original or expected size.
    return code[:size]
