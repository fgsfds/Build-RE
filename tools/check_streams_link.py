"""Verify the DOS stream libraries in isolated PowerSlave and Exhumed programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_program, read_test_image
from wlink_verification import contributions, require, verify_object


# WLINK pulls these members on demand, interleaved with the vendor runtime.
# Columns are PowerSlave and Exhumed sizes, calls, and native records.
MEMBERS = {
    "fopen": ((557, 642), (15, 16), 6),
    "flushall": ((52, 52), (1, 1), 1),
    "fclose": ((322, 323), (14, 14), 1),
    "ioexit": ((99, 105), (2, 2), 3),
    "allocfp": ((255, 253), (5, 5), 11),
}
SOURCES = (*(name + ".c" for name in MEMBERS), "rtstream.h")


def check_archive(text, library):
    prefix = f"Module: {library}("
    actual = [line for line in text.splitlines() if line.startswith(prefix)]
    expected = [f"{prefix}C:\\{name}.c)" for name in MEMBERS]
    require(actual == expected, f"Wrong stream members or order in {library}")


def check(stage, *, european=False):
    target = "streame" if european else "streams"
    image, text, symbols = read_test_image(stage, target)
    check_archive(text, "rtio_e.lib" if european else "rtio.lib")
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    modules = {}
    for name in (*MEMBERS, "iotest"):
        stem = name[:6] + "_e" if european and name != "flushall" else name
        blob = (stage / f"{stem}.obj").read_bytes()
        parts = contributions(text, name + ".c")
        verify_object(image, symbols, parts, blob)
        modules[name] = blob, parts

    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "eu") != european:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        for name, (sizes, calls, records) in MEMBERS.items():
            tails = ("__purgefp_",) if name == "ioexit" else ()
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, tail_targets=tails)
            size, count = sizes[european], calls[european]
            require(result == (size, records, count, records), f"Unexpected {name} coverage")
            print(f"{release} {name}: {size} bytes, {records} native LE records, {count} calls MATCH")


def check_output(run):
    require((run / "STREAM.DAT").read_bytes() == b"\x1a\x00\xff", "Wrong binary stream contents")


if __name__ == "__main__":
    check_program("streams", __doc__, SOURCES, check, outputs=check_output,
                  variants={"streame": partial(check, european=True)})
