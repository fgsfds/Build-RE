"""Verify the native HMI modules and optionally test only configuration I/O."""
import json
from pathlib import PureWindowsPath

from c_restoration import (
    INPUTS, TARGETS, code_entries, code_span, digest, instruction_sites, link_code_section,
    load_manifest, loader_records, read_object, restored_debug,
)
from watcom_demand import address_ranges
from wlink_program import STDIO, check_program, read_test_image
from wlink_verification import (
    compare_object, contributions, native_records, require, verify_layout, verify_object,
)


PINS = {
    **STDIO,
    "H/dos.h": "ba2f96187f557305d52f260b6f1e50d60ce87c32e8742e68a959427aa0275ee0",
    "H/i86.h": "14f0a3daed5226486cb9f35febd5823aee9bc5c6b53794afee8486400decb2bc",
}
SOURCES = ("ipx.c", "ipx_mono.c", "netbios.c", "netnow.c", "hmiregs.h",
           "hminet.h", "hmiini.h", "hmisos.h", "profile.c", "vinit.c")
ORDER = ("netasm", "ipx", "ipx_mono", "vinit", "profile", "netbios", "netnow")


def verify_voice(debug, symbols, part):
    module, = (i for i, (_, path) in enumerate(debug.modules)
               if PureWindowsPath(path.decode("ascii")).name.lower() == "vdata.c")
    (origin, size), = [(base, n) for _, (owner, obj, base, n) in address_ranges(debug.segments)
                       if owner == module and obj == 3]
    publics = sorted((address, name.decode("ascii"))
                     for address, obj, owner, _, name in debug.globals if obj == 3 and owner == module)
    require(len(publics) == 27 and publics[0][0] == origin and size == 500, "Voice globals differ")
    ends = [address for address, _ in publics[1:]] + [origin + size]
    fields = [(name, end - address) for (address, name), end in zip(publics, ends)]
    verify_layout(debug, symbols, "vdata.c", part, fields)


def verify_module(image, symbols, blob, parts, unit, release, info, spans, debug):
    """Check the complete native object. Credit only original verified instruction ranges."""
    ranges = []
    linked, matched = link_code_section(blob, unit, release, info, spans, debug, matched_ranges=ranges)
    span = code_span(unit, release, spans)
    _, base, size = parts["_TEXT"]
    sections, publics = read_object(blob)
    entries = sorted((off, name) for idx, off, name in publics if sections[idx]["cls"] == "CODE")
    require(size == span["size"] and entries == code_entries(debug, span["offset"], size),
            f"Moved HMI entries in {unit['name']}")
    if matched != size:
        # A partial match returns concatenated slices. Use the complete input
        # object to prove WLINK preserved even the uncredited function.
        linked, = [s["data"] for s in sections if s and s["cls"] == "CODE"]
    calls, count = compare_object(image, symbols, parts, linked, blob)
    sites = {a - span["offset"] + base for a in instruction_sites(ranges, spans)}
    records = native_records(image, base, size)
    credited = sum(all(pos in sites for pos in range(at, at + 4)) for at, *_ in records)
    return len(sites), credited, calls, count


def check(stage):
    image, text, symbols = read_test_image(stage, "hmi")
    units = {u["name"]: u for u in load_manifest()["units"]}
    units["netasm"] = dict(name="netasm", span="netasm.s")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    modules = {}
    for name in (*ORDER, "vdata", "hmitest"):
        blob = (stage / f"{name}.obj").read_bytes()
        if name == "netasm":
            parts = contributions(text, "netasm.asm", required={"_TEXT"})
        elif name == "vdata":
            parts = contributions(text, "vdata.asm", required={"_BSS"})
        else:
            parts = contributions(text, name + ".c")
        verify_object(image, symbols, parts, blob)
        modules[name] = blob, parts
    for section, names in (("_TEXT", ORDER), ("_BSS", ("ipx", "vdata", "netbios", "netnow"))):
        for left, right in zip(names, names[1:]):
            obj, at, length = modules[left][1][section]
            require(modules[right][1][section][:2] == (obj, at + length),
                    f"Unexpected {section} boundary after {left}")
    for release, *_ in TARGETS:
        info = {"loader": loader_records(release)}
        debug = restored_debug(release)
        verify_voice(debug, symbols, modules["vdata"][1]["_BSS"])
        covered = [verify_module(image, symbols, *modules[n], units[n], release, info,
                                 spans[release], debug) for n in ORDER]
        size, credited, calls, records = map(sum, zip(*covered))
        require((size, credited, calls, records) == (15786, 414, 308, 429), "HMI coverage differs")
        print(f"{release}: {size} instruction bytes, {credited} credited LE records, "
              f"{calls} calls and {records} native text relocations checked")


def verify_outputs(run):
    result = run / "netnow.ini"
    require(digest(result) == "403ae5f427e7cdba3bf09f656d05f8368e0386604ee63833127c219e628840f4",
            "Synthetic NETNOW configuration differs")
    print(f"Configuration round trip: {result.stat().st_size} bytes MATCH")


if __name__ == "__main__":
    check_program("hmi", __doc__, SOURCES, check, pins=PINS, tasm=True,
                  extra_files=("netasm.asm", "vdata.asm"), outputs=verify_outputs)
