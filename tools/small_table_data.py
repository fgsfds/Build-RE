"""Typed audio, handle-mode and decimal-scale data, without executable inputs."""
from hashlib import sha256
from struct import pack

EXPONENTS = (216, 108, 54, 27, 14, 8, 4, 1)
PAN_SHA256 = "9ab6e5b404c2fbcbf56dae4a1ca2889d7521636aab4bcca2f0ffd23528ebbb02"
POW10_SHA256 = "6387003cc27b73b7676f49b4892c606796268f52e101630f5cdcf390aa9790bd"
TABLES = {
    "ail_pan_graph": ("ail_pan_graph.s", 128,
        {0xbe64: PAN_SHA256, 0xbcac: PAN_SHA256, 0xc050: PAN_SHA256}),
    "watcom_pow10_table": ("watcom_pow10.s", 80,
        {0x64fc: POW10_SHA256, 0x6418: POW10_SHA256, 0x6728: POW10_SHA256}),
    "watcom_iomode_fields": ("watcom_iomode.s", 88, {
        0xce74: "8cb9c69d1bd737a2c8000e6d15f95ef4834be9481d91b95ff6faddcf21fa2fc4",
        0xccbc: "4ac30bfbddfb3a5a69c07b711feb51cc0e2ba22202ec4b242e63763fe8e700a8",
        0xd060: "8b27b473505fa1ba59f551b4f64ad9bc4a9b860b8a29764d2430aec9205dc4a2"}),
}


def integer_binary64(value):
    """Round a positive integer to a normal finite binary64, ties to even."""
    if type(value) is not int or value <= 0:
        raise ValueError("Decimal multiplier must be a positive integer")
    exponent = value.bit_length() - 1
    shift = exponent - 52
    if shift <= 0:
        significand = value << -shift
    else:
        significand, remainder = divmod(value, 1 << shift)
        halfway = 1 << (shift - 1)
        if remainder > halfway or remainder == halfway and significand & 1:
            significand += 1
        if significand == 1 << 53:
            significand >>= 1
            exponent += 1
    if exponent > 1023:
        raise ValueError("Decimal multiplier exceeds finite binary64")
    bits = ((exponent + 1023) << 52) | (significand - (1 << 52))
    return pack("<Q", bits)


def table_bytes(kind, origin):
    if kind not in TABLES or type(origin) is not int or origin not in TABLES[kind][2]:
        raise ValueError("Unknown small-table kind or placement")
    source, size, pins = TABLES[kind]
    if kind == "ail_pan_graph":
        # Inferred matching rule, supported by Q7 mixer use and unity at 63/64.
        body = bytes(2 * position if position < 63 else 128 for position in range(128))
    elif kind == "watcom_iomode_fields":
        body = pack("<I20II", 20, 1, 2, 2, 3, 2, *([0] * 15), origin + 4)
    else:
        body = b"".join(pack("<h", exponent) + integer_binary64(10 ** exponent) for exponent in EXPONENTS)
    if (len(body), sha256(body).hexdigest()) != (size, pins[origin]):
        raise ValueError("Typed small table failed independent span pin")
    return body


def verify_small_table(span, row, code=None):
    kind = row["kind"]
    origin = span.get("object_relative_offset", span["offset"])
    body = table_bytes(kind, origin)
    source, size, _ = TABLES[kind]
    if (span.get("object") != 3 or span["source"] != source or span["size"] != size or
            span.get("bindings") != {"CODE_ORG": origin} or
            row != dict(offset=0, size=size, kind=kind) or span.get("data_ranges") != [row] or
            (code is not None and code != body)):
        raise ValueError("Small-table fields or placement differ")
    expected = [[84, 7, 0, 3, origin + 4]] if kind == "watcom_iomode_fields" else []
    if [relocation[:5] for relocation in span["relocations"]] != expected:
        raise ValueError("Small table needs its exact pointer relocation layout")
