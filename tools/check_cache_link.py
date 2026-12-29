"""Check the standalone DOS cache test after WMAKE and WLINK finish."""
import json

from c_restoration import (
    INPUTS, TARGETS, link_code_section, load_manifest, loader_records, read_object, restored_debug,
)
from remaining_state_data import DECLARATIONS, fields
from wlink_program import check_program, read_test_image
from wlink_verification import (
    compare_object, contributions, local_symbols, native_records, object_parts, require, verify_object,
)


def verify_state(release, debug, sections, symbols, slots, cache):
    """Check relative layout independently of the subsystem's DGROUP base."""
    kind = "named_scalar_default_fields"
    records = fields(release, kind)
    state = b"".join(records[i].body for i, (label, _, _) in enumerate(DECLARATIONS[kind])
                     if label.startswith("cache1d.c::"))
    require(len(state) == 24 and sections["_DATA"] == state, "Cache initial values differ")
    require(slots["_BSS"][1] + slots["_BSS"][2] == cache["_BSS"][1], "Noncontiguous cache BSS")
    for first, last, size in (("_cachestart", "_groupfil", 24), ("_filehandle", "_fileoffs", 49680)):
        origin = debug.symbol("cache1d.c", first, 3)
        require(debug.symbol("cache1d.c", last, 3) + 4 == origin + size, "Unexpected cache bounds")
        base = symbols[first][1]
        for addr, selector, _, _, name in debug.globals:
            if selector == 3 and origin <= addr < origin + size:
                label = name.decode("ascii")
                require(symbols.get(label) == (2, base + addr - origin), f"Wrong cache layout at {label}")


def check(stage):
    image, text, symbols = read_test_image(stage, "cache")
    verify_object(image, symbols, contributions(text, "ctest.c"), (stage / "ctest.obj").read_bytes())
    check_cache(stage, image, text, symbols)


def check_cache(stage, image, text, symbols):
    """Use the same cache checks in the standalone and engine links."""
    slots = contributions(text, "grpslot.c")
    cache = contributions(text, "cache1d.c")
    blob = (stage / "cache1d.obj").read_bytes()
    verify_object(image, symbols, slots, (stage / "grpslot.obj").read_bytes())
    verify_object(image, symbols, cache, blob)
    private = []
    secs, _ = read_object(blob, local_publics=private)
    local = local_symbols({}, cache, object_parts(secs), private)
    require(set(local) == {"_cachesize"} and local["_cachesize"] != symbols.get("_cachesize"),
            "Expected an independent cache limit")
    sections = {s["name"]: bytes(s["data"]) for s in secs if s}
    unit = next(u for u in load_manifest()["units"] if u["name"] == "cache1d")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, *_ in TARGETS:
        debug = restored_debug(release)
        verify_state(release, debug, sections, symbols | local, slots, cache)
        code, size = link_code_section(blob, unit, release, {"loader": loader_records(release)},
                                       spans[release], debug)
        calls, records = compare_object(image, symbols, cache, code, blob)
        # A displaced operand can cross a page in the engine program.
        # compare_object checks both records, but it is still one site.
        sites = {row[0] for row in native_records(image, cache["_TEXT"][1], size)}
        require((size, calls, len(sites)) == (1951, 30, 134), "Unexpected cache coverage")
        print(f"{release}: {size} bytes, {calls} calls, {records} WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("cache", __doc__, ("cache1d.c", "cache1d.h", "grpslot.c", "grpslot.h"), check)
