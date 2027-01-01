"""Exercise seven verified Watcom menu and cinema routines without starting a game."""
import argparse
import json
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, UC_PROT_EXEC, UC_PROT_READ
from unicorn.x86_const import UC_X86_REG_EAX as EAX, UC_X86_REG_EDX as EDX, UC_X86_REG_EBX as EBX
from unicorn.x86_const import UC_X86_REG_EIP as EIP, UC_X86_REG_ESP as ESP, UC_X86_REG_ECX as ECX

import c_restoration as cr
from timezone_scene_data import fields

CODE = 0x400000
STOP = CODE + 0xff000
STACK = 0x800000
ROUTINES = ("ResetZoom_", "DoCinemaText_", "CheckBeforeScene_",
            "showmap_", "DoAfterCinemaScene_", "CheckForEscape_", "DoFailedFinalScene_")
CALLS = ("DoLastLevelCinema_", "GoToTheCinema_", "FadeOut_", "EraseScreen_", "GrabPalette_",
         "BlackOut_", "DrawTheMap_", "KB_KeyWaiting_", "KB_Getch_", "PlayLocalSound_",
         "ReadyCinemaText_", "overwritesprite_", "AdvanceCinemaText_", "WaitVBL_", "nextpage_",
         "setview_", "CDplaying_", "fadecdaudio_", "FadeToWhite_")


def check(actual, expected):
    if actual != expected:
        raise ValueError(f"Cinema behavior differs: {actual!r} != {expected!r}")


def exercise(obj, unit, release, spans):
    debug = cr.restored_debug(release)
    ranges = []
    linked, _ = cr.link_code_section(obj, unit, release, cr.loader_context(release),
                                     spans, debug, matched_ranges=ranges)
    names = {name.decode(): address + (CODE if section == 1 else 0)
             for address, section, _, _, name in debug.globals if section in (1, 3)}
    entries = {names[name] for name in ROUTINES}
    track, = (n for n in names if n.lower() == "playcdtrack_")
    stubs = {names[name]: name for name in (*CALLS, track)}

    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(CODE, 0x100000, UC_PROT_READ | UC_PROT_EXEC)
    cpu.mem_map(STACK - 4096, 4096)
    # Preserve relative branches, including the return shared with showmap.
    offset = 0
    for start, length in ranges:
        if CODE + start in entries:
            cpu.mem_write(CODE + start, linked[offset:offset + length])
            entries.remove(CODE + start)
        offset += length
    check(entries, set())

    # Direct operands are still relative to the data object, mapped at zero.
    data = ("_nBeforeScene", "_nAfterScene", "_nCinemaSeen", "_overscanindex",
            "_zoomsize", "_StaticSound", "_cinematile", "_nScreenWidth", "_nScreenHeight")
    for page in {names[n] & ~4095 for n in data} | {(names["_StaticSound"] + 62) & ~4095}:
        cpu.mem_map(page, 4096)
    for group, name in enumerate(("_nBeforeScene", "_nAfterScene")):
        scenes = fields("cinema_scene_fields", release, group)
        check(names[name], scenes.origin)
        cpu.mem_write(scenes.origin, scenes.body)
    cpu.mem_write(names["_overscanindex"], pack("<h", 249))

    def callback(machine, address, _size, _context):
        if address not in stubs:
            return
        name = stubs[address]
        sp = machine.reg_read(ESP)
        cleanup = 0
        event = (name,)
        if name in ("GoToTheCinema_", "FadeOut_", "EraseScreen_", "ReadyCinemaText_"):
            event += (machine.reg_read(EAX),)
        if name == "DrawTheMap_":
            event += tuple(machine.reg_read(reg) for reg in (EAX, EDX, EBX))
            machine.reg_write(EAX, destination)
        if name == "KB_KeyWaiting_":
            machine.reg_write(EAX, waiting)
        if name == "KB_Getch_":
            machine.reg_write(EAX, 0xfeed0000 | key)
        if name == "CDplaying_":
            machine.reg_write(EAX, playing)
        if name == "setview_":
            event += tuple(machine.reg_read(reg) for reg in (EAX, EDX, EBX, ECX))
        if name in ("PlayLocalSound_", track):
            event += (machine.reg_read(EAX), machine.reg_read(EDX))
        if name == "overwritesprite_":
            event += tuple(machine.reg_read(reg) for reg in (EAX, EDX, EBX, ECX))
            event += unpack("<II", machine.mem_read(sp + 4, 8))
            cleanup = 8
        if name == "AdvanceCinemaText_":
            # Only AX controls the loop. Leave nonzero bits in the high word.
            machine.reg_write(EAX, 0xfeed0000 | next(results))
        log.append(event)
        machine.reg_write(EIP, unpack("<I", machine.mem_read(sp, 4))[0])
        machine.reg_write(ESP, sp + 4 + cleanup)

    log = []
    cpu.hook_add(UC_HOOK_CODE, callback)

    def invoke(name, *args):
        log.clear()
        for reg, value in zip((EAX, EDX, EBX), args):
            cpu.reg_write(reg, value)
        cpu.reg_write(ESP, STACK - 4)
        cpu.mem_write(STACK - 4, pack("<I", STOP))
        cpu.emu_start(names[name], STOP, count=200)
        check((cpu.reg_read(EIP), cpu.reg_read(ESP)), (STOP, STACK))
        return cpu.reg_read(EAX)

    cpu.mem_write(names["_zoomsize"], pack("<i", 997))
    cpu.mem_write(names["_StaticSound"] + 62, pack("<H", 0xf113))
    invoke("ResetZoom_")
    check(log, [("PlayLocalSound_", 0xf113, 0)])
    check(cpu.mem_read(names["_zoomsize"], 4), bytes(4))

    cpu.mem_write(names["_cinematile"], pack("<h", 282))
    frame = [("overwritesprite_", 0, 0, 282, 0, 2, 0),
             ("AdvanceCinemaText_",), ("WaitVBL_",), ("nextpage_",)]
    for steps in ([0], [1, 0], [0xffff, 1, 0]):
        results = iter(steps)
        invoke("DoCinemaText_", 0xdead0005)
        check(log, [("ReadyCinemaText_", 5)] + frame * len(steps))

    fade = [("FadeOut_", 0), ("EraseScreen_", 249), ("GrabPalette_",), ("BlackOut_",)]
    for level in range(1, 21):
        for destination in (level, 11 if level != 11 else 8):
            cpu.mem_write(names["_nCinemaSeen"], bytes(60))
            expected = fade + {5: [("GoToTheCinema_", 3)], 20: [("DoLastLevelCinema_",)]}.get(level, [])
            expected.append(("DrawTheMap_", 3, level, 19))
            if destination == 11:
                expected.append(("GoToTheCinema_", 1))
            check(invoke("showmap_", 3, level, 19), destination)
            check(log, expected)
            seen = [0] * 30
            seen[1] = int(destination == 11)
            seen[3] = int(level == 5)
            check(cpu.mem_read(names["_nCinemaSeen"], 60), pack("<30h", *seen))
            invoke("CheckBeforeScene_", destination)
            check(log, [("DoLastLevelCinema_",)] if destination == 20 else [])
        invoke("DoAfterCinemaScene_", level)
        scene = {10: 5, 15: 7, 20: 6}.get(level)
        check(log, [("GoToTheCinema_", scene)] if scene else [])

    for playing in (0, 1):
        cpu.mem_write(names["_nScreenWidth"], pack("<h", 320))
        cpu.mem_write(names["_nScreenHeight"], pack("<h", 200))
        invoke("DoFailedFinalScene_")
        expected = [("setview_", 0, 0, 319, 199), ("CDplaying_",)]
        if playing:
            expected.append(("fadecdaudio_",))
        check(log, expected + [(track, 9, 1), ("FadeToWhite_",), ("GoToTheCinema_", 4)])

    for waiting in (0, 1):
        for key in range(256):
            check(invoke("CheckForEscape_"), int(waiting and key == 27))
            check(log, [("KB_KeyWaiting_",)] + [("KB_Getch_",)] * waiting)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="directory containing the three PAUL objects")
    args = parser.parse_args()
    unit = next(u for u in cr.load_manifest()["units"] if u["name"] == "paul")
    spans = json.loads((cr.INPUTS / "source-spans.json").read_bytes())
    for release in cr.RELEASE_DEFINES:
        stem, = (s for r, s, _ in cr.compile_targets_for_unit(unit) if r == release)
        obj = (args.build / (stem.upper() + ".OBJ")).read_bytes()
        exercise(obj, unit, release, spans[release])
        print(release, "zoom reset, three text loops, 40 map paths, 20 after-scenes,",
              "two final-scene paths and 512 keyboard cases passed")
