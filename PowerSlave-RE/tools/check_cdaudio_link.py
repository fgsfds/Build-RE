"""Verify the three MSCDEX objects in separate native Watcom programs."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from check_scripts_link import PINS as SCRIPT_PINS
from wlink_coverage import verify_module
from wlink_program import STDIO, check_alignment, check_program, read_test_image
from wlink_verification import contributions, require, verify_object


PINS = {
    **STDIO,
    **{name: SCRIPT_PINS[name] for name in ("H/dos.h", "H/i86.h", "H/string.h")},
}
# Name, CODE, native LE records, relative calls and string bytes.
PROFILES = {
    "us": ("cdus", 3881, 185, 54, 176),
    "eu": ("cdeu", 3906, 186, 56, 205),
    "sept": ("cdsept", 3884, 185, 54, 176),
}


def check(stage, *, variant="us"):
    name, size, records, calls, strings = PROFILES[variant]
    release, = (release for release, (tag, _) in RELEASE_DEFINES.items() if tag == variant)
    image, text, symbols = read_test_image(stage, name)
    blob = (stage / (name + ".obj")).read_bytes()
    module = contributions(text, "cdaudio.c")
    verify_object(image, symbols, module, blob)
    require(tuple(module[key][2] for key in ("CONST", "_DATA", "_BSS")) == (strings, 30, 496),
            "Unexpected CD audio storage")
    driver = contributions(text, "cdtest.c")
    test = "cdtest_s.obj" if variant == "sept" else "cdtest.obj"
    verify_object(image, symbols, driver, (stage / test).read_bytes())
    check_alignment(image, module, driver, 1)

    unit = next(u for u in load_manifest()["units"] if u["name"] == "cdaudio")
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    result = verify_module(image, symbols, blob, module, unit, release,
                           loader_context(release), spans[release], restored_debug(release))
    require(result == (size, records, calls, records), "Unexpected CD audio coverage")
    print(f"{release} CD audio: {size} bytes, {calls} calls, {records} WLINK LE relocations MATCH")


if __name__ == "__main__":
    check_program("cdus", __doc__, ("cdaudio.c",), check, pins=PINS,
                  variants={"cdeu": partial(check, variant="eu"),
                            "cdsept": partial(check, variant="sept")})
