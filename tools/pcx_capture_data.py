"""Typed Build PCX header and six-bit DAC palette, without binary inputs.

Published declaration provenance: docs/PCX-DATA.md and PCX-DATA-NOTICE.txt.
"""
from hashlib import sha256
from struct import pack

ORIGINS = (0xaf62, 0xadb2, 0xb15a)
SHA256 = "0cb1733a1e5bb52b091c61bcc0a510c0e675756f3a4cf35c6d21c045ca3e7f34"
RANGES = [dict(offset=0, size=128, kind="pcx_capture_header"), dict(offset=128, size=48, kind="vga16_capture_palette")]


def header_bytes():
    width, height = 320, 200
    bounds_and_resolution = pack("<4B6H", 10, 5, 1, 8, 0, 0, width - 1, height - 1, width, height)
    color_map = bytes(shade * 8 for shade in range(16) for component in range(3))
    # Reserved byte, plane count, bytes per line, palette info, screen sizes.
    format_fields = pack("<2B4H", 0, 1, width, 0, 0, 0)
    return bounds_and_resolution + color_map + format_fields + bytes(54)


def palette_bytes():
    """Matching RGB representation: EGA bit weights, including brown at six."""
    return bytes(21 if color == 6 and bit == 1 else 21 * (color >> 3) + 42 * ((color >> bit) & 1)
                 for color in range(16) for bit in (2, 1, 0))


def capture_bytes():
    header, palette = header_bytes(), palette_bytes()
    body = header + palette
    if (len(header), len(palette), sha256(body).hexdigest()) != (128, 48, SHA256):
        raise ValueError("Typed screenshot fields failed independent span pin")
    return body


def verify_capture_data(span, row, code=None):
    origin = span.get("object_relative_offset", span["offset"])
    if (span.get("object") != 3 or span["source"] != "pcx_capture_data.s" or origin not in ORIGINS or
            span["size"] != 176 or span.get("bindings") != {"CODE_ORG": origin} or
            span.get("data_ranges") != RANGES or row not in RANGES or span["relocations"] or
            (code is not None and code != capture_bytes())):
        raise ValueError("Screenshot fields or placement differ from typed declarations")
