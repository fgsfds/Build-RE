"""Verify the DOS descriptor and buffered I/O members of both Watcom profiles."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, restored_debug
from wlink_coverage import verify_module
from wlink_program import check_archive, check_program, ordered_modules, read_test_image
from wlink_verification import require, verify_layout


# Extraction order, PowerSlave and Exhumed bytes, CODE fixups and relative calls.
MEMBERS = {
    "iomode": (106, 106, 5, 1),
    "accss": (59, 59, 0, 1),
    "isatt": (30, 39, 0, 0),
    "lseek": (65, 67, 0, 1),
    "filelen": (61, 61, 0, 3),
    "tell": (17, 17, 0, 1),
    "qread": (31, 31, 0, 1),
    "close": (5, 5, 0, 0),
    "_clse": (50, 53, 0, 2),
    "remove": (5, 5, 0, 0),
    "unlnk": (31, 33, 0, 1),
    "ioalloc": (119, 119, 0, 2),
    "ftell": (48, 48, 0, 1),
    "fgets": (99, 105, 0, 1),
    "vprintf": (23, 17, 1, 1),
}
VARIANTS = ("_clse", "isatt", "lseek", "qread", "unlnk", "ioalloc", "ftell", "fgets", "vprintf")
TAILS = {"close": ("__close_",), "remove": ("unlink_",)}
# The driver also references the vendor open, write, fopen and fclose.
# Only require contiguous placement inside each run of restored members.
RUNS = (
    ("fdtest", "iomode", "accss"),
    ("isatt",),
    ("lseek", "filelen", "tell", "qread", "close", "_clse", "remove", "unlnk"),
    ("ioalloc", "ftell", "fgets"),
    ("vprintf",),
)


def check_providers(text, library):
    """Check the driver's provider sequence up to the Watcom startup module."""
    check_archive(text, library, MEMBERS)
    providers = ("open", "write", "fopen", "fclose", "cstrt386")
    expected = [r"Module: fdtest.obj(C:\fdtest.c)"]
    for names, support in zip(RUNS, providers, strict=True):
        expected.extend(f"Module: {library}(C:\\{name}.c)" for name in names if name != "fdtest")
        expected.append(f"Module: clib3r.lib({support})")
    actual = [line for line in text.splitlines() if line.startswith("Module: ")]
    require(actual[:len(expected)] == expected, "Wrong DOS file providers")


def check(stage, *, european=False):
    target = "files_e" if european else "files"
    image, text, symbols = read_test_image(stage, target)
    check_providers(text, "rtfd_e.lib" if european else "rtfd.lib")
    stems = {n: n[:6] + "_e" for n in VARIANTS} if european else None
    modules = {}
    for names in RUNS:
        modules.update(ordered_modules(stage, image, text, symbols, names, stems=stems))
    require(tuple(modules) == ("fdtest", *MEMBERS), "Wrong descriptor module order")
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "eu") != european:
            continue
        debug = restored_debug(release)
        info = {"loader": loader_records(release)}
        verify_layout(debug, symbols, "iomode", modules["iomode"][1]["_DATA"],
                      (("___NFiles", 4), ("___init_mode", 80), ("__iomode", 4)))
        for name, (ps, eu, records, calls) in MEMBERS.items():
            size = eu if european else ps
            result = verify_module(image, symbols, *modules[name], units[name], release, info,
                                   spans[release], debug, tail_targets=TAILS.get(name, ()))
            require(result == (size, records, calls, records), f"Unexpected {name} coverage")
        total = sum(sizes[european] for sizes in MEMBERS.values())
        print(f"{release}: {len(MEMBERS)} file modules, {total} bytes and 88 data bytes MATCH")


def check_output(run):
    require((run / "FDTEST.DAT").read_bytes() == b"ab\nc\x1a\xff", "Wrong file contents")
    require(not (run / "FDTEST.TMP").exists(), "Scratch file was not removed")


if __name__ == "__main__":
    sources = (*(name + ".c" for name in MEMBERS), "rtmode.h", "rtstream.h", "rtargs.h")
    check_program("files", __doc__, sources, check, outputs=check_output,
                  variants={"files_e": partial(check, european=True)})
