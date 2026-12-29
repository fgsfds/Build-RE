"""Verify the native HMI modules and optionally test only configuration I/O."""
import json
from pathlib import PureWindowsPath

from c_restoration import INPUTS, TARGETS, digest, load_manifest, loader_records, restored_debug
from watcom_demand import address_ranges
from wlink_coverage import verify_module
from wlink_program import STDIO, check_program, read_test_image
from wlink_verification import contributions, require, verify_layout, verify_object


PINS = {
    **STDIO,
    "H/dos.h": "ba2f96187f557305d52f260b6f1e50d60ce87c32e8742e68a959427aa0275ee0",
    "H/i86.h": "14f0a3daed5226486cb9f35febd5823aee9bc5c6b53794afee8486400decb2bc",
}
SOURCES = ("ipx.c", "ipx_mono.c", "netbios.c", "netnow.c", "hmiregs.h",
           "hminet.h", "hmiini.h", "hmisos.h", "profile.c", "vdata.c", "vinit.c")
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
        require((size, credited, calls, records) == (16170, 425, 308, 429), "HMI coverage differs")
        print(f"{release}: {size} instruction bytes, {credited} credited LE records, "
              f"{calls} calls and {records} native text relocations checked")


def verify_outputs(run):
    result = run / "netnow.ini"
    require(digest(result) == "403ae5f427e7cdba3bf09f656d05f8368e0386604ee63833127c219e628840f4",
            "Synthetic NETNOW configuration differs")
    print(f"Configuration round trip: {result.stat().st_size} bytes MATCH")


if __name__ == "__main__":
    check_program("hmi", __doc__, SOURCES, check, pins=PINS, tasm=True,
                  extra_files=("netasm.asm",), outputs=verify_outputs)
