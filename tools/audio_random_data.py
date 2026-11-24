"""Read Apogee's published typed RandomTable initializer, never game binaries."""
from hashlib import sha256
from pathlib import Path
import re
from struct import pack

SOURCES = Path(__file__).resolve().parent / "inputs" / "apogee-random"
SOURCE_PINS = {
    "_rt_rand.h": "2c148310adb7d153d70aa9162f63538ccacb5d5e4e870e6cb963101670711c41",
    "rt_rand.c": "71739617bde7787c3c178312c20e43c1893c822d8f48b369c7615b41dddf2d04",
}
TABLE_SHA256 = "cc4bd438000908b1499c193d10e6ee157918ad40fda23bf919f2de5aaad985f7"
DATA_SHA256 = "51f23b9ebbd896e76f1c0e69b8dcfbe0afb042e50fe0d571ac727ae54b016f63"


def source_initializers(sources=SOURCES):
    texts = {}
    for name, digest in SOURCE_PINS.items():
        original = (sources / name).read_bytes()
        if sha256(original).hexdigest() != digest:
            raise ValueError("Published Apogee random source failed pinned verification: " + name)
        texts[name] = original.decode("ascii")
    header = texts["_rt_rand.h"]
    sizes = re.findall(r"^#define SIZE_OF_RANDOM_TABLE\s+(\d+)\s*$", header, re.MULTILINE)
    declarations = re.findall(r"\bunsigned char RandomTable\[\s*SIZE_OF_RANDOM_TABLE\s*\]\s*=\s*\{([0-9,\s]+)\};", header)
    indexes = re.findall(r"^static int sndindex\s*=\s*(\d+);\s*$", texts["rt_rand.c"], re.MULTILINE)
    if sizes != ["2048"] or len(declarations) != 1 or indexes != ["0"]:
        raise ValueError("Unexpected Apogee random declarations")
    table = bytes(int(value) for value in declarations[0].split(","))
    body = table + pack("<I", int(indexes[0]))
    if len(table) != 2048 or sha256(table).hexdigest() != TABLE_SHA256 or sha256(body).hexdigest() != DATA_SHA256:
        raise ValueError("Published random initializer differs from independent executable pins")
    return table, int(indexes[0])


def packed_data():
    table, index = source_initializers()
    return table + pack("<I", index)


def nasm_source():
    table, index = source_initializers()
    lines = ["; GPL-2.0-or-later; Copyright (C) 1994-1995 Apogee Software, Ltd.",
             "; Published RandomTable declaration; original license preserved in inputs/apogee-random.",
             "_RandomTable:"]
    for offset in range(0, len(table), 16):
        lines.append("    db " + ", ".join(str(value) for value in table[offset:offset + 16]))
    lines.extend(("_sndindex:", f"    dd {index}"))
    return "\n".join(lines) + "\n"
