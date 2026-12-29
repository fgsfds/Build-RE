"""Check the WLINK placement of the restored Build routines and the cache."""
import json

from c_restoration import (
    INPUTS, TARGETS, link_code_section, load_manifest, loader_records, read_object, restored_debug,
)
from check_cache_link import check_cache
from wlink_program import check_program, read_test_image
from wlink_verification import compare_object, contributions, require, verify_object


def in_object_order(unit, blob):
    """Require a complete registered set before comparing a partial engine."""
    sections, publics = read_object(blob)
    code, = (i for i, sec in enumerate(sections) if sec and sec["cls"] == "CODE")
    entries = sorted((off, name) for seg, off, name in publics if seg == code)
    names = [name for _, name in entries]
    require(entries and entries[0][0] == 0 and len({off for off, _ in entries}) == len(entries)
            and sorted(names) == sorted(unit["functions"]), "Unexpected engine entries")
    return dict(unit, functions=names)


def check(stage):
    image, text, symbols = read_test_image(stage, "engine")
    verify_object(image, symbols, contributions(text, "btest.c"), (stage / "btest.obj").read_bytes())
    check_cache(stage, image, text, symbols)
    blob = (stage / "engine.obj").read_bytes()
    parts = contributions(text, "engine.c")
    verify_object(image, symbols, parts, blob)
    engine = next(u for u in load_manifest()["units"] if u["name"] == "engine")
    unit = in_object_order(engine, blob)
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, *_ in TARGETS:
        info = {"loader": loader_records(release)}
        # Verify every entry at its original position first. The native check
        # then covers the complete object in WCC order, including all calls.
        code, size = link_code_section(blob, unit, release, info, spans[release], restored_debug(release))
        calls, records = compare_object(image, symbols, parts, code, blob)
        require((len(unit["functions"]), size, calls, records) == (46, 10386, 65, 351),
                "Unexpected engine coverage")
        print(f"{release} engine: {size} bytes, {calls} calls, {records} WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("engine", __doc__, ("engine.c", "build95.h", "buildaux.h",
                                       "cache1d.c", "cache1d.h", "grpslot.c", "grpslot.h"), check)
