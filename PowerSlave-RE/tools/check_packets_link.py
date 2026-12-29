"""Check input, packet handling and recording with isolated transports for each release."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_records, read_object, restored_debug
from check_replay_link import verify_state
from wlink_coverage import verify_module
from wlink_program import STDIO, check_program, ordered_modules, read_test_image
from wlink_verification import require


SOURCES = ("input.c", "net.c", "record.c", "input.h", "net.h", "player.h",
           "status.h", "record.h", "save.h", "build95.h", "keyboard.h")
PINS = {
    **STDIO,
    "H/string.h": "7b5e9dfad7588bea54e19c87a72de5e72fcb3ff062b0b4b2f6d9652d40ef3eeb",
    "H/stdarg.h": "ddc782c553543ad86ac7bdca6d4270f34ccb989871cd7c6832d8bab87df817fc",
}
PROFILES = {
    "us": ("packets", {}, (1765, 75, 46, 75)),
    "eu": ("pkteu", {"net": "net_e", "pkttest": "pktest_e"}, (1777, 75, 46, 75)),
    "sept": ("pktsept", {"input": "input_s", "net": "net_s", "pkttest": "pktest_s"},
             (1758, 64, 50, 64)),
}


def check(stage, variant="us"):
    target, stems, network = PROFILES[variant]
    early = variant == "sept"
    expected = {
        "input": (1263, 74, 20, 74) if early else (1175, 77, 12, 77),
        "net": network,
        "record": (637, 42, 12, 42),
    }
    tails = {
        "input": ("CONTROL_ClearButton_", "KB_FlushKeyboardQueue_"),
        "net": ("RefreshBackground_",) if early else ("UpdateInputs_",),
    }
    image, text, symbols = read_test_image(stage, target)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    modules = ordered_modules(stage, image, text, symbols, (*expected, "pkttest"), stems=stems)

    sections, _ = read_object(modules["record"][0])
    state, = (s["data"] for s in sections if s and s["name"] == "_DATA")
    release, = [name for name, (profile, _) in RELEASE_DEFINES.items() if profile == variant]
    debug = restored_debug(release)
    info = {"loader": loader_records(release)}
    verify_state(release, debug, state, modules["record"][1], symbols)
    for name, counts in expected.items():
        jumps = tails.get(name, ())
        selected = name == ("input" if early else "net")
        result = verify_module(image, symbols, *modules[name], units[name], release, info,
                               spans[release], debug, partial=selected, tail_targets=jumps)
        require(result == counts, f"Unexpected {name} coverage")
        size, records, calls, _ = result
        print(f"{release} {name}: {size} bytes, {records} native LE records, "
              f"{calls} calls, tail jumps {len(jumps)} MATCH")


if __name__ == "__main__":
    check_program("packets", __doc__, SOURCES, check, pins=PINS, variants={
        "pkteu": partial(check, variant="eu"),
        "pktsept": partial(check, variant="sept"),
    })
