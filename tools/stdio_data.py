"""Typed initializers for the historical packed 32-bit Watcom FILE bank.

The historical consumers establish the 26-byte stride and buffer-base member.
Modern Watcom's third member is a stream link; see docs/STDIO-DATA.md.
No original image is read by this model.
"""
from dataclasses import dataclass
from hashlib import sha256
from struct import pack

FILE_FORMAT = "<IiIIiIH"  # cursor, count, buffer base, flags, handle, size, pushback.
FILE_SIZE, FILE_COUNT = 26, 20
FORCE_OFFSET, FIELDS_SIZE, TOTAL_SIZE = 525, 529, 532
PINS = {
    "powerslave-us-retail": (0xcc00, 0x276b94, "ceac00cb0ddb91f443ada1fcb136f1198877d19b85715a5a205923f344fb437c"),
    "exhumed-eu-retail": (0xca48, 0x276b6c, "6294d3fdac4a151dc828c76c409e4876f27b9fc8ace61c1d859532054219ac67"),
    "powerslave-1996-09-24-modified": (0xcdec, 0x26d3f0, "cac38341e721febe85fd824916fdd14e2759b2c37f54f291c0446e17a8a71ca6"),
}


@dataclass(frozen=True)
class StdioData:
    offset: int
    open_streams: int
    digest: str

    @property
    def bindings(self):
        return dict(CODE_ORG=self.offset, OPEN_STREAMS=self.open_streams)

    @property
    def fields(self):
        standard = b"".join(pack(FILE_FORMAT, 0, 0, 0, flags, handle, 0, 0)
                            for handle, flags in enumerate((1, 2, 2, 3, 2)))
        unused = pack(FILE_FORMAT, 0, 0, 0, 0, 0, 0, 0) * (FILE_COUNT - 5)
        # Temporary filename seed, unaligned O_TEXT dword, and retained BSS pointer.
        return standard + unused + pack("<BII", ord("a"), 0x100, self.open_streams)

    @property
    def body(self):
        fields = self.fields
        padding = bytes((-(self.offset + len(fields))) % 4)
        return fields + padding


def stdio_data(release):
    if release not in PINS:
        raise ValueError("Unknown stdio data release")
    model = StdioData(*PINS[release])
    if (len(model.fields), len(model.body), sha256(model.body).hexdigest()) != (FIELDS_SIZE, TOTAL_SIZE, model.digest):
        raise ValueError("Typed stdio data failed independent pin")
    return model


def verify_stdio_fields(span, row, code=None):
    model = stdio_data(row.get("release"))
    origin = span.get("object_relative_offset", span["offset"])
    field_row = dict(offset=0, size=FIELDS_SIZE, kind="watcom_stdio_fields", release=row["release"])
    alignment_row = dict(offset=FIELDS_SIZE, size=TOTAL_SIZE - FIELDS_SIZE, kind="zero_alignment", boundary=4)
    if (row != field_row or span.get("data_ranges") != [field_row, alignment_row] or
            span.get("object") != 3 or origin != model.offset or span["size"] != TOTAL_SIZE or
            span["source"] != "watcom_stdio.s" or span.get("bindings") != model.bindings or
            (code is not None and code[:FIELDS_SIZE] != model.fields)):
        raise ValueError("Stdio fields differ from typed FILE layout or placement")
    if len(span["relocations"]) != 1 or span["relocations"][0][:5] != [FORCE_OFFSET, 7, 16, 3, model.open_streams]:
        raise ValueError("Stdio force pointer needs its exact BSS relocation")
