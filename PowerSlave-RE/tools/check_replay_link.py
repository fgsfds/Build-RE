"""Check the native recording and save objects plus an optional DOS round trip."""
import json
from struct import pack

from c_restoration import (
    INPUTS, TARGETS, link_code_section, load_manifest, loader_records, read_object, restored_debug,
)
from remaining_state_data import DECLARATIONS, fields
from wlink_program import STDIO, check_program, read_test_image
from wlink_verification import (
    compare_object, contributions, require, verify_layout, verify_object,
)


def verify_state(release, debug, state, parts, symbols):
    kind = "game_dispatch_state_fields"
    records = fields(release, kind)
    expected = b"".join(records[i].body for i, (label, _, _) in enumerate(DECLARATIONS[kind])
                        if label.startswith("_record_"))
    require(len(expected) == 10 and state == expected, "Recording initial state differs")
    verify_layout(debug, symbols, "record.c", parts["_DATA"],
                  (("_record_mode", 2), ("_record_limit", 4), ("_record_index", 4)))
    verify_layout(debug, symbols, "record.c", parts["_BSS"],
                  (("_record_buffer", 16384), ("_record_file", 4), ("_record_head", 6)))


def check(stage):
    image, text, symbols = read_test_image(stage, "replay")
    units = {row["name"]: row for row in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    modules = {}
    expected = {"record": (637, 12, 42), "save": (1079, 55, 59)}
    for name in (*expected, "rtest"):
        blob = (stage / f"{name}.obj").read_bytes()
        parts = contributions(text, f"{name}.c")
        verify_object(image, symbols, parts, blob)
        modules[name] = blob, parts
    sections, _ = read_object(modules["record"][0])
    state, = (s["data"] for s in sections if s and s["name"] == "_DATA")
    for release, *_ in TARGETS:
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        verify_state(release, debug, state, modules["record"][1], symbols)
        for name, counts in expected.items():
            blob, parts = modules[name]
            code, size = link_code_section(blob, units[name], release, info, spans[release], debug)
            calls, records = compare_object(image, symbols, parts, code, blob)
            require((size, calls, records) == counts, f"Unexpected {name} coverage")
            print(f"{release} {name}: {size} bytes, {calls} calls, {records} WLINK LE relocations MATCH")


def expected_recording():
    samples = bytes((i * 37 ^ 0xa5) & 0xff for i in range(16384 + 37))
    return pack("<4sh", b"OBOL", 3) + samples


def expected_save():
    """Construct the test world from the DOS field widths, independently of the C code."""
    sector = pack("<16xI17x", 8192)
    wall = pack("<i28x", -1024)
    sprites = bytes(4095 * 43) + pack("<41xh", 17)
    links = bytes(2 * (1025 + 4096 + 4096) * 2)
    clipping = bytes(2 * 1600 * 2)
    view = pack("<hiBi512xhhhiiih", 0, 0, 0, 0, 0, 0, 0, 0x01020304, 0, 0, 7)
    return pack("<h", 1) + sector + pack("<h", 1) + wall + sprites + links + clipping + view


def verify_outputs(run):
    save = expected_save()
    for name, expected in (("test.rec", expected_recording()), ("save0.gam", save), ("save1.gam", save)):
        require((run / name).read_bytes() == expected, f"Incorrect {name}")
        print(f"{name}: {len(expected)} bytes MATCH")


if __name__ == "__main__":
    check_program("replay", __doc__, ("record.c", "record.h", "save.c", "save.h", "build95.h"),
                  check, pins=STDIO, outputs=verify_outputs)
