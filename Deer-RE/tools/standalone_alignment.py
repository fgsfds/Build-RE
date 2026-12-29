"""Alignment between standalone Watcom routines and linker contributions."""
from dataclasses import dataclass

from rdh import OBJECTS


# Byte sequences used by Watcom for an unreachable tail before the next routine.
NOPS = (b"", b"\x90", b"\x8b\xc0", b"\x8d\x40\x00")


@dataclass(frozen=True)
class Alignment:
    name: str
    address: int
    boundary: int
    compiler: bool

    @property
    def payload(self):
        if self.boundary not in (2, 4, 16) or self.compiler and self.boundary != 4:
            raise ValueError(f"Unexpected alignment for {self.name}")
        size = -self.address % self.boundary
        if not size:
            raise ValueError(f"No space for alignment at {self.address:#x}")
        return NOPS[size] if self.compiler else bytes(size)

    def span(self):
        return self.name, self.address, len(self.payload), {}

    def generate(self, address, fixups, c_source, asm_source):
        if address != self.address or fixups or c_source.exists() or asm_source.exists():
            raise ValueError(f"Conflicting alignment provider for {self.name}")
        return self.payload


def watcom_align(name, address):
    return Alignment(name, address, 4, True)


def link_align(name, address, boundary):
    return Alignment(name, address, boundary, False)


def verify(image, alignments):
    """Require the original filler after a terminal transfer and no LE references."""
    targets = {OBJECTS[0].base + f.target_offset for f in image.fixups.values()
               if f.target_object == 1}
    excluded = 0
    for row in alignments:
        expected = row.payload
        at = image.file_offset(row.address)
        before = image.blob[at - 5:at]
        if not (before[-1] == 0xc3 or before[-3] == 0xc2
                or before[-2] == 0xeb or before[-5] == 0xe9):
            raise ValueError(f"Missing terminal return or jump before {row.name}")
        if image.blob[at:at + len(expected)] != expected:
            raise ValueError(f"Unexpected alignment bytes in {row.name}")
        if any(site in targets or site in image.fixups
               for site in range(row.address, row.address + len(expected))):
            raise ValueError(f"Relocation in or targeting {row.name}")
        excluded += len(expected)
    return excluded
