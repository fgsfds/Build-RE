"""Verify the shared AIL XMIDI object and its offline driver test."""
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, read_object, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("ailxmidi.c", "ailxmidi.h", "aildefs.h")
PINS = {
    "H/stdlib.h": "4e14c82775dd96c4cd42255c64fc81e33ef0cd9ce8ceb2853265351a4cfafd15",
    "H/string.h": "7b5e9dfad7588bea54e19c87a72de5e72fcb3ff062b0b4b2f6d9652d40ef3eeb",
}


def check(stage):
    image, text, symbols = read_test_image(stage, "xmidi")
    modules = ordered_modules(stage, image, text, symbols, ("ailxmidi", "xmitest"))
    blob, parts = modules["ailxmidi"]
    unit, = [u for u in load_manifest()["units"] if u["name"] == "ailxmidi"]
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    _, start, size = parts["_TEXT"]
    _, publics = read_object(blob)
    require(start % 16 == 0 and size == 6964 and len(publics) == 58
            and [name for _, _, name in publics] == unit["functions"]
            and symbols["AILXMIDI_start_"] == (1, start)
            and symbols["AILXMIDI_end_"] == (1, start + size - 244),
            "Unexpected XMIDI functions or page lock boundaries")
    for release in RELEASE_DEFINES:
        info = {"loader": loader_records(release)}
        result = verify_module(image, symbols, blob, parts, unit, release, info,
                               spans[release], restored_debug(release), partial=True)
        require(result == (6589, 50, 102, 50), "Unexpected XMIDI coverage")
        print(f"{release} XMIDI: {result[0]} instruction bytes, {result[1]} native LE records, "
              f"{result[2]} calls MATCH")


if __name__ == "__main__":
    check_program("xmidi", __doc__, SOURCES, check, pins=PINS)
