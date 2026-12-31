"""Verify the retail and September switch and run-list programs linked by WLINK."""
from functools import partial
import json

from c_restoration import INPUTS, RELEASE_DEFINES, load_manifest, loader_context, restored_debug
from c_storage import address_ranges, module_at
from runlist_data import default_runlist
from wlink_coverage import verify_module
from wlink_program import check_program, ordered_modules, read_test_image
from wlink_verification import require, verify_layout


SOURCES = ("runlist.c", "switch.c", "build95.h", "player.h", "channel.h",
           "status.h", "runlist.h", "switch.h", "sound.h", "trigdat.h", "buildaux.h")
PINS = {"H/stdarg.h": "ddc782c553543ad86ac7bdca6d4270f34ccb989871cd7c6832d8bab87df817fc"}


def check_runlist_storage(debug, release):
    """Check the original dispatch table, recursion counter and complete event pools."""
    bank = default_runlist(release, False)
    counter = default_runlist(release, True)
    code = {(name.decode(), addr) for addr, obj, _, _, name in debug.globals if obj == 1}
    entries = {(name, addr) for name, addr in bank.bindings.items() if name.endswith("_")}
    require(len(entries) * 4 == len(bank.body) and entries <= code, "Wrong original run-list callbacks")
    fields = (
        ("_RunCount", 2), ("_nRadialSpr", 2), ("_nStackCount", 4),
        ("_ChannelList", 2), ("_ChannelLast", 2), ("_funclist", len(bank.body)),
    )
    bss = (
        ("_sRunStack", 200 * 4), ("_RunFree", 25600 * 2),
        ("_channel", 4096 * 8), ("_RunData", 25600 * 8),
        ("_nRadialOwner", 4), ("_nDamageRadius", 4), ("_nRadialDamage", 4),
        ("_RunChain", 2), ("_NewRun", 2),
    )
    extents = {entry for _, entry in address_ranges(debug.segments)}
    owner = module_at(debug, 3, bank.offset, 1)
    for layout, size in ((fields, 12 + len(bank.body) + 4), (bss, 289584)):
        start = debug.symbol("runlist.c", layout[0][0], 3)
        require((owner, 3, start, size) in extents, "Wrong original run-list storage extent")
        at = start
        for name, length in layout:
            require(debug.symbol("runlist.c", name, 3) == at, f"Wrong original location for {name}")
            at += length
        if layout is fields:
            # The private recursion counter and two alignment bytes
            # follow the 38 September or 39 retail function pointers.
            require(at == counter.offset == bank.offset + len(bank.body), "Wrong recursion counter")
            at += len(counter.body) + 2
        require(at == start + size, "Wrong original run-list storage order")


def check_driver_layout(symbols, bss, september):
    """Check the complete test BSS, including the private observation counters."""
    obj, base, size = bss
    require(obj == 2, "Wrong event driver BSS object")
    cursor = base
    for name, length in (
        ("_PlayerList", 8 * 64), ("_sintable", 2048 * 2), ("_channel", 4096 * 8),
        ("_sRunStack", 200 * 4), ("_RunFree", 25600 * 2), ("_wall", 3 * 32),
        ("_RunData", 25600 * 8), (None, 8 * 4), ("_StaticSound", 2 * 2), (None, 4 * 4),
        ("_nRadialOwner", 4), ("_nDamageRadius", 4), ("_nRadialDamage", 4),
        ("_totalmoves", 4), ("_nStackCount", 4), ("_funclist", 154 if september else 158),
        ("_sector", 2 * 37), ("_nSwitchSound", 2), ("_ChannelList", 2), ("_RunCount", 2),
        ("_RunChain", 2), ("_ChannelLast", 2), ("_nRadialSpr", 2), ("_NewRun", 2),
        ("_sprite", 3 * 43),
    ):
        if name:
            require(symbols.get(name) == (obj, cursor), f"Wrong event driver location for {name}")
        require(not any(other != name and seg == obj and cursor <= addr < cursor + length
                        for other, (seg, addr) in symbols.items()), f"Overlap at driver offset {cursor:#x}")
        cursor += length
    require(cursor == base + size, "Wrong event driver BSS extent")


def check(stage, *, september=False):
    target = "evsept" if september else "events"
    image, text, symbols = read_test_image(stage, target)
    units = {u["name"]: u for u in load_manifest()["units"]}
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    stems = {"runlist": "runlis_s", "switch": "switch_s", "evtest": "evtest_s"} if september else None
    modules = ordered_modules(stage, image, text, symbols, ("runlist", "switch", "evtest"), stems=stems)
    switches = modules["switch"][1]

    for release, (variant, _) in RELEASE_DEFINES.items():
        if (variant == "sept") != september:
            continue
        debug = restored_debug(release)
        info = loader_context(release)
        check_runlist_storage(debug, release)
        check_driver_layout(symbols, modules["evtest"][1]["_BSS"], september)
        verify_layout(debug, symbols, "switch.c", switches["_DATA"],
                      [("_LinkCount", 2), ("_SwitchCount", 2)])
        verify_layout(debug, symbols, "switch.c", switches["_BSS"],
                      [("_SwitchData", 32768), ("_LinkMap", 8192)])
        run = verify_module(image, symbols, *modules["runlist"], units["runlist"],
                            release, info, spans[release], debug, partial=True)
        switch = verify_module(image, symbols, *modules["switch"], units["switch"],
                               release, info, spans[release], debug)
        require(run == ((2810, 147, 39, 147) if september else (2775, 145, 37, 145)),
                "Run-list coverage differs")
        # With the longer run list, one retail switch operand now
        # crosses a page and takes two native LE records.
        require(switch == ((2709, 167, 29, 167) if september else (2890, 179, 37, 179)),
                "Switch coverage differs")
        size, credited, calls, records = map(sum, zip(run, switch))
        print(f"{release}: {size} instruction bytes, {credited} credited LE records, "
              f"{calls} calls and {records} native text relocations checked")


if __name__ == "__main__":
    check_program("events", __doc__, SOURCES, check, pins=PINS,
                  variants={"evsept": partial(check, september=True)})
