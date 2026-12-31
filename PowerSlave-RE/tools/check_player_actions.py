"""Exercise selected Watcom routines in isolation. Requires Unicorn 2.1.4."""
import argparse
import json
from math import isqrt
from pathlib import Path
from struct import pack, unpack

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE
from unicorn.x86_const import UC_X86_REG_EAX as EAX, UC_X86_REG_EDX as EDX, UC_X86_REG_EBX as EBX
from unicorn.x86_const import UC_X86_REG_ECX as ECX, UC_X86_REG_EIP as EIP, UC_X86_REG_ESP as ESP

import c_restoration as cr
from c_literals import literal_index

CODE = 0x400000
STOP = CODE + 0xff000
STACK = 0x800000
ROUTINES = {"gun": ("WeaponCanFire_", "CheckClip_"), "move": ("AboveNear_", "GetUpAngle_"),
            "status": ("RefreshStatus_",)}
CALLS = ("lsqrt_", "GetMyAngle_", "bail2dos_", "BuildStatusAnim_", "SetPlayerItem_",
         "SetHealthFrame_", "SetMagicFrame_", "SetAirFrame_")


def check(actual, expected):
    if actual != expected:
        raise ValueError(f"Unexpected player behavior {actual!r}, expected {expected!r}")


def signed(n):
    return (n + 0x80000000) % 0x100000000 - 0x80000000


def exercise(build, units, release, spans):
    debug = cr.restored_debug(release)
    names = {name.decode(): address + (CODE if section == 1 else 0)
             for address, section, _, _, name in debug.globals if section in (1, 3)}
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(0, CODE, UC_PROT_READ | UC_PROT_WRITE)
    cpu.mem_map(CODE, 0x100000, UC_PROT_READ | UC_PROT_EXEC)
    cpu.mem_map(STACK - 4096, 4096, UC_PROT_READ | UC_PROT_WRITE)
    context = cr.loader_context(release)
    retail = cr.RELEASE_DEFINES[release][0] != "sept"
    for key, routines in ROUTINES.items():
        unit = units[key]
        if key == "move" and retail:
            routines += ("FindSectorCenter_",)
        entries = {names[n] for n in routines}
        stem, = (s for r, s, _ in cr.compile_targets_for_unit(unit) if r in (None, release))
        obj = (build / (stem.upper() + ".OBJ")).read_bytes()
        ranges = []
        linked, _ = cr.link_code_section(obj, unit, release, context, spans, debug,
                                         matched_ranges=ranges)
        offset = 0
        for start, length in ranges:
            if CODE + start in entries:
                entries.remove(CODE + start)
                cpu.mem_write(CODE + start, linked[offset:offset + length])
            offset += length
        check(entries, set())

    log = []
    stubs = {names[name]: name for name in CALLS}
    diagnostic, = literal_index(release)[b"illegal value for nPlayerLives #%d\n\0"]

    def callback(machine, address, _size, _context):
        if address not in stubs:
            return
        name = stubs[address]
        sp = machine.reg_read(ESP)
        x, y = machine.reg_read(EAX), signed(machine.reg_read(EDX))
        if name == "bail2dos_":
            # Return after recording the diagnostic to check the caller's stack cleanup.
            log.append((name, *unpack("<II", machine.mem_read(sp + 4, 8))))
        elif name == "lsqrt_":
            log.append((name, x))
            machine.reg_write(EAX, isqrt(x))
        elif name in ("SetHealthFrame_", "SetMagicFrame_", "SetAirFrame_"):
            log.append((name, x) if name == "SetHealthFrame_" else (name,))
        else:
            log.append((name, x, y))
            if name == "GetMyAngle_":
                machine.reg_write(EAX, 603)
        machine.reg_write(EIP, unpack("<I", machine.mem_read(sp, 4))[0])
        machine.reg_write(ESP, sp + 4)

    cpu.hook_add(UC_HOOK_CODE, callback)

    def invoke(name, *args):
        log.clear()
        for i, reg in enumerate((EAX, EDX, EBX, ECX)):
            cpu.reg_write(reg, args[i] if i < len(args) else 0xbadd0000 + i)
        cpu.reg_write(ESP, STACK - 4)
        cpu.mem_write(STACK - 4, pack("<I", STOP))
        cpu.emu_start(names[name], STOP, count=500)
        check((cpu.reg_read(EIP), cpu.reg_read(ESP)), (STOP, STACK))
        return signed(cpu.reg_read(EAX))

    def put(name, offset, fmt, *values):
        cpu.mem_write(names[name] + offset, pack("<" + fmt, *values))

    # Player 2 uses weapon 3, ammo type 5 and view sector 7.
    put("_PlayerList", 2 * 64 + 50, "h", 3)
    put("_nPlayerViewSect", 2 * 2, "h", 7)
    for flags in (0, 0x2000, 0xdfff, 0xffff):
        put("_SectFlag", 7 * 2, "H", flags)
        for water in (0, 1):
            for cost in (0, 1, 3):
                put("_WeaponInfo", 3 * 64 + 26, "hhhh", 5, 0, cost, water)
                for stock in (-1, 0, 1, 2, 3):
                    put("_PlayerList", 2 * 64 + 32 + 5 * 2, "h", stock)
                    can_fire = (water or not flags & 0x2000) and stock >= cost
                    check(invoke("WeaponCanFire_", 2), int(can_fire))
    for clip in (-1, 0, 1, 99, 103):
        for stock in (-1, 0, 98, 99, 100):
            put("_PlayerList", 2 * 64 + 36, "h", stock)
            put("_nPlayerClip", 2, "hhh", 17, clip, 19)
            invoke("CheckClip_", 2)
            after = clip if clip > 0 else min(stock, 99)
            check(cpu.mem_read(names["_nPlayerClip"] + 2, 6), pack("<hhh", 17, after, 19))

    # A chain through sectors 3, 4 and 5 must use only the top sector.
    put("_sprite", 2 * 43 + 33, "h", 1)
    put("_NearSector", 0, "hhh", 3, 2, 6)
    put("_SectAbove", 2 * 4, "iiiii", -1, 4, 5, -1, -1)
    for n, ceiling in enumerate((-90, -50, -10, -11, -30, 20), start=1):
        put("_sector", n * 37 + 12, "i", ceiling)
    for count, distance, z, expected in ((0, 1, 0, -90), (1, 2039, 0, -30),
                                        (1, 2040, 0, -90), (2, 1, -31, -50),
                                        (2, 1, -30, -30), (3, 1, 20, 20)):
        put("_sprite", 2 * 43 + 8, "i", z)
        put("_NearCount", 0, "h", count)
        put("_NearFar", 0, "iii", distance, 0, 0)
        check(invoke("AboveNear_", 2), expected)
    put("_sprite", 2 * 43, "iii", -3, 7, -30)
    for x, y, z in ((0, 3, 240), (-3, 7, -290), (60000, -70000, -29), (0x7fffffff, 4, 0x7fffffff)):
        put("_sprite", 5 * 43, "iii", x, y, z)
        square = ((x + 3) ** 2 + (y - 7) ** 2) % 0x100000000
        dz = signed(z - 9 - (-30 + 13))
        check(invoke("GetUpAngle_", 2, 13, 5, -9), 603)
        check(log, [("lsqrt_", square), ("GetMyAngle_", isqrt(square), -(dz // 16) - dz // 256)])
    if retail:
        out = CODE - 16
        for points, center in [([(6, -5)], (6, -5)), ([(5, -3), (-12, 20), (2, 2)], (-1, 6)),
                               ([(0x7fffffff, 8), (1, -9)], (-1073741824, 0))]:
            put("_sector", 37, "hh", 5, len(points))
            for i, point in enumerate(points, start=5):
                put("_wall", 32 * i, "ii", *point)
            invoke("FindSectorCenter_", 1, out, out + 4)
            check(unpack("<ii", cpu.mem_read(out, 8)), center)

    put("_nLocalPlayer", 0, "i", 2)
    put("_nPlayerItem", 4, "h", -1)
    put("_numpages", 0, "h", 3)
    for lives in range(-1, 7):
        for keys in range(16):
            put("_nPlayerLives", 4, "h", lives)
            put("_PlayerList", 2 * 64 + 20, "H", (keys << 12) | 0xfff)
            put("_barpages", 0, "h", -1)
            invoke("RefreshStatus_")
            expected = [("bail2dos_", diagnostic, 2)] if lives not in range(6) else []
            expected.append(("BuildStatusAnim_", 145 + lives * 2, 0))
            expected.extend(("BuildStatusAnim_", 37 + 2 * i, 0) for i in range(4) if keys & (1 << i))
            expected.extend([("SetPlayerItem_", 2, -1), ("SetHealthFrame_", 0),
                             ("SetMagicFrame_",), ("SetAirFrame_",)])
            check(log, expected)
            check(cpu.mem_read(names["_barpages"], 2), pack("<h", 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=Path, help="fresh C build containing the per-release OMF objects")
    args = parser.parse_args()
    units = {u["name"]: u for u in cr.load_manifest()["units"]}
    spans = json.loads((cr.INPUTS / "source-spans.json").read_bytes())
    for release in cr.RELEASE_DEFINES:
        exercise(args.build, units, release, spans[release])
        print(release, "weapons, movement and HUD checks passed")
