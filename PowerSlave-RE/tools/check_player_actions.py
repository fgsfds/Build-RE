"""Exercise selected Watcom routines in isolation. Requires Unicorn 2.1.4."""
import argparse
import json
from math import isqrt
from pathlib import Path
from struct import pack, unpack
from tempfile import TemporaryDirectory

from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32, UC_PROT_EXEC, UC_PROT_READ, UC_PROT_WRITE
from unicorn.x86_const import UC_X86_REG_EAX as EAX, UC_X86_REG_EDX as EDX, UC_X86_REG_EBX as EBX
from unicorn.x86_const import UC_X86_REG_ECX as ECX, UC_X86_REG_EIP as EIP, UC_X86_REG_ESP as ESP

import c_restoration as cr
from c_literals import literal_index
from c_storage import address_ranges, module_at

CODE = 0x400000
STOP = CODE + 0xff000
STACK = 0x800000
ROUTINES = {"gun": ("WeaponCanFire_", "CheckClip_"),
            "move": ("AboveNear_", "GetUpAngle_", "GetSpriteHeight_", "FindPlayer_",
                     "SetQuake_", "clipwall_"),
            "snake": ("FindSnakeEnemy_",),
            "view": ("FlushMessageLine_", "RefreshBackground_"),
            "status": ("RefreshStatus_",)}
CALLS = ("cansee_", "PlotCourseToSprite_", "GetAngleToSprite_", "ksqrt_",
         "lsqrt_", "GetMyAngle_", "bail2dos_", "BuildStatusAnim_", "SetPlayerItem_",
         "SetHealthFrame_", "SetMagicFrame_", "SetAirFrame_",
         "setview_", "MaskStatus_", "overwritesprite_")


def check(actual, expected):
    if actual != expected:
        raise ValueError(f"Unexpected player behavior {actual!r}, expected {expected!r}")


def signed(n):
    return (n + 0x80000000) % 0x100000000 - 0x80000000


def short(n):
    return (n + 0x8000) % 0x10000 - 0x8000


def check_wall(invoke, put):
    # Reversing either wall axis leaves the inclusive bounding box intact.
    for x1, x2 in ((-7, 5), (5, -7)):
        for y1, y2 in ((15, 25), (25, 15)):
            put("_wall", 3 * 32, "iih", x1, y1, 7)
            put("_wall", 7 * 32, "ii", x2, y2)
            for distance in (0, 5, -3):
                radius = int(distance / 2)
                for x in (-10, -9, -7, 0, 5, 7, 8):
                    for y in (12, 13, 15, 20, 25, 27, 28):
                        inside = -7 - radius <= x <= 5 + radius and 15 - radius <= y <= 25 + radius
                        check(short(invoke("clipwall_", x, y, 3, distance)), int(inside))


def check_visibility(invoke, put, log, visible):
    # A negative caller sprite suppresses turning. Rejected candidates
    # must consume neither a line-of-sight result nor a turn.
    put("_sprite", 3 * 43, "iii", 20, 10, -4096)
    put("_sprite", 3 * 43 + 33, "h", 6)
    put("_sprite", 3 * 43 + 21, "h", 17)
    for height, scale in ((0, 255), (45, 3), (-8, 1), (32767, 255)):
        put("_tilesizy", 17 * 2, "h", height)
        put("_sprite", 3 * 43 + 18, "B", scale)
        check(invoke("GetSpriteHeight_", 3), 4 * height * scale)
    put("_tilesizy", 17 * 2, "h", 40)
    put("_sprite", 3 * 43 + 18, "B", 50)
    for i, target in enumerate((5, 8, 9)):
        put("_PlayerList", 64 * i + 6, "h", target)
        put("_sprite", target * 43 + 33, "h", 2 + i)
    put("_sprite", 8 * 43, "iiih", -235, 265, -50, 256)
    put("_sprite", 9 * 43, "iiih", 44, 19, -82, 1)
    second = ("cansee_", -235, 265, -7730, 3, 20, 10, -12096, 6)
    third = ("cansee_", 44, 19, -7762, 4, 20, 10, -12096, 6)
    put("_nTotalPlayers", 0, "h", 3)
    for flags, x, y in ((0, 20, 10), (0x8101, 20, 10), (1, 276, 10), (256, 20, -246)):
        put("_sprite", 5 * 43, "iiiH", x, y, 45, flags)
        for start in (3, -3):
            for results, expected in (((1,), 8), ((0, 1), 9), ((0, 0), -1)):
                visible[:] = results
                check(short(invoke("FindPlayer_", start, 1)), expected)
                calls = [second, third][:len(results)]
                if start > 0 and expected >= 0:
                    calls.append(("PlotCourseToSprite_", 3, expected))
                check(log, calls)
                check(visible, [])
    put("_sprite", 5 * 43, "iiih", -25579, 10, 45, 257)
    visible[:] = [1]
    check(short(invoke("FindPlayer_", 3, -1)), 5)
    check(log, [("cansee_", -25579, 10, -7635, 2, 20, 10, -12096, 6),
                ("PlotCourseToSprite_", 3, 5)])
    for count, distance in ((0, 1), (3, 0)):
        put("_nTotalPlayers", 0, "h", count)
        check(short(invoke("FindPlayer_", 3, distance)), -1)
        check(log, [])


def check_quake(cpu, names, invoke, put, log):
    # The source player bypasses the usual attenuation and both clamps.
    put("_sprite", 3 * 43, "ii", -75, 42)
    put("_nTotalPlayers", 0, "h", 3)
    for i, (target, dx, dy) in enumerate(((3, 0, 0), (6, -513, 1024), (8, 256, 0))):
        put("_PlayerList", i * 64 + 6, "h", target)
        put("_sprite", target * 43, "ii", -75 + dx, 42 + dy)
    for strength in (0, 1, 4, 5, 15, 16, 75, 76):
        put("_nQuake", 0, "iiii", 0, 47, 1300, 999)
        invoke("SetQuake_", 3, strength)
        check(log, [("ksqrt_", 0), ("ksqrt_", 25), ("ksqrt_", 1)])
        attenuated = strength * 256 // 5
        check(unpack("<iiii", cpu.mem_read(names["_nQuake"], 16)),
              (strength * 256, 47 if attenuated < 256 else min(3840, attenuated),
               min(3840, max(1300, strength * 256)), 999))


def check_snake_pool(debug):
    # The 50 snake records and the two index arrays fill the original
    # BSS contribution together with the eight players and free count.
    base = debug.symbol("snake.c", "_nPlayerSnake", 3)
    at = base
    for name, size in (("_nPlayerSnake", 8 * 2), ("_SnakeList", 50 * 32),
                       ("_nSnakesFree", 4), ("_nSnakePlayer", 50 * 2),
                       ("_SnakeFree", 50 * 2)):
        check(debug.symbol("snake.c", name, 3), at)
        at += size
    owner = module_at(debug, 3, base, at - base)
    check([size for _, (module, obj, start, size) in address_ranges(debug.segments)
           if (module, obj, start) == (owner, 3, base)], [at - base])


def check_snake(cpu, names, invoke, put, log, angles):
    # The first tied candidate wins. Angular distance is directional.
    put("_nSnakePlayer", 6, "h", 2)
    put("_PlayerList", 2 * 64 + 6, "h", 7)
    put("_SnakeList", 3 * 32, "hh", -1, 4)
    put("_sprite", 4 * 43 + 23, "h", 8)
    put("_sprite", 4 * 43 + 33, "h", 5)
    for target, status, flags in ((5, 89, 1), (6, 150, 257), (7, 100, 257), (8, 91, 0),
                                  (9, 90, 0x8001), (10, 90, 1), (11, 149, 256), (12, 99, 257)):
        put("_sprite", target * 43 + 35, "h", status)
        put("_sprite", target * 43 + 12, "H", flags)
        put("_nextspritesect", target * 2, "h", target + 1 if target < 12 else -1)
    put("_headspritesect", 5 * 2, "h", 5)
    for headings, winner in (((9, 2046, 2046), 11), ((0, 8, 8), 11), ((3, 4, 5), 12)):
        angles.update(zip((10, 11, 12), headings))
        check(short(invoke("FindSnakeEnemy_", 3)), winner)
        check(log, [("GetAngleToSprite_", 4, n) for n in (10, 11, 12)])
        check(unpack("<hh", cpu.mem_read(names["_SnakeList"] + 96, 4)), (winner, 4))
    put("_headspritesect", 5 * 2, "h", -1)
    for previous, result, stored in ((12, -1, 11), (-24, -1, -25), (-25, 7, 7)):
        put("_SnakeList", 96, "h", previous)
        check(short(invoke("FindSnakeEnemy_", 3)), result)
        check(unpack("<hh", cpu.mem_read(names["_SnakeList"] + 96, 4)), (stored, 4))
        check(log, [])


def view_return(obj, names, reference, origin):
    # Both background routines jump back into the uncounted end of
    # analyzesprites. Load only the matching register pops and return.
    sections, publics = cr.read_object(obj)
    segment, = (i for i, s in enumerate(sections) if s and s["cls"] == "CODE")
    code = sections[segment]["data"]
    offsets = {name: pos for seg, pos, name in publics if seg == segment}
    stop = offsets["ResetView_"]
    ref_end = names["ResetView_"] - origin
    tail = bytes(code[stop - 7:stop])
    check(tail, reference[ref_end - 7:ref_end])
    check(offsets["analyzesprites_"] < stop - 7, True)
    check(any(f.segment == segment and f.offset < stop and f.offset + f.width > stop - 7
              for f in cr.read_fixups(obj)), False)
    for following, size in (("RefreshBackground_", 6), ("PushScreenSettings_", 7)):
        cr.c_shared_returns.check_return(tail[-size:])
        end = offsets[following]
        check(code[end - 5], 0xe9)
        delta, = unpack("<i", code[end - 4:end])
        check(end + delta, stop - size)
        check(names[following] + delta, names["ResetView_"] - size)
    return tail


def check_background(invoke, put, log):
    for field, value in (("Left", 7), ("Top", 8), ("Right", 155), ("Bottom", 90)):
        put("_nView" + field, 0, "h", value)
    put("_nBackgroundPic", 0, "h", 27)
    put("_tilesizx", 2 * 27, "h", 8)
    put("_tilesizy", 2 * 27, "h", 6)
    for width, height in ((0, 0), (7, 0), (16, 6), (17, 11)):
        put("_nScreenWidth", 0, "h", width)
        put("_nScreenHeight", 0, "h", height)
        row = [("overwritesprite_", x, 0, 27 + i % 2, -32, 0, 0)
               for i, x in enumerate(range(0, width, 8))]
        invoke("FlushMessageLine_")
        check(log, row)
        invoke("RefreshBackground_")
        expected = [("setview_", 0, 0, width - 1, height - 1), ("MaskStatus_",)]
        tile = 27
        for y in range(0, height, 6):
            for x in range(0, width, 8):
                expected.append(("overwritesprite_", x, y, tile, -32, 0, 0))
                tile = 28 if tile == 27 else 27
        check(log, expected + [("setview_", 7, 8, 155, 90)])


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
    occupied = set()
    for key, routines in ROUTINES.items():
        unit = units[key]
        if key == "move" and retail:
            routines += ("FindSectorCenter_",)
        entries = {names[n]: n for n in routines}
        stem, = (s for r, s, _ in cr.compile_targets_for_unit(unit) if r in (None, release))
        obj = (build / (stem.upper() + ".OBJ")).read_bytes()
        ranges = []
        info = context
        if key == "view":
            span = cr.code_span(unit, release, spans)
            with TemporaryDirectory() as tmp:
                ref = cr.assemble(cr.select_nasm(), Path(tmp), span["source"], **span["bindings"])
            info = dict(context, references={span["source"]: ref})
        linked, _ = cr.link_code_section(obj, unit, release, info, spans, debug, matched_ranges=ranges)
        if key == "view":
            tail = view_return(obj, names, ref, CODE + span["offset"])
            start = names["ResetView_"] - len(tail)
            check(occupied.isdisjoint(range(start, names["ResetView_"])), True)
            occupied.update(range(start, names["ResetView_"]))
            cpu.mem_write(start, tail)
        if key == "status":
            # The complete HUD object includes several of this test's
            # callees. Load only the refresh body so the stubs stay separate.
            (base, size), = ranges
            lo = names["RefreshStatus_"] - CODE
            hi = names["InitStatus_"] - CODE
            check(base <= lo < hi <= base + size, True)
            linked = linked[lo - base:hi - base]
            ranges = [(lo, hi - lo)]
        if key == "move":
            # SetQuake jumps into FindPlayer's return sequence. Run both
            # at their compiler spacing and move the ksqrt stub along
            # with its caller. Neither the jump nor the call is patched.
            sections, publics = cr.read_object(obj)
            code = {name: pos for seg, pos, name in publics if sections[seg]["cls"] == "CODE"}
            quake = names["FindPlayer_"] + code["SetQuake_"] - code["FindPlayer_"]
            names["ksqrt_"] += quake - names["SetQuake_"]
            names["SetQuake_"] = quake
        offset = 0
        for start, length in ranges:
            if CODE + start in entries:
                routine = entries.pop(CODE + start)
                span = range(names[routine], names[routine] + length)
                check(occupied.isdisjoint(span), True)
                occupied.update(span)
                cpu.mem_write(names[routine], linked[offset:offset + length])
            offset += length
        check(entries, {})

    log, visible, angles = [], [], {}
    stubs = {names[name]: name for name in CALLS}
    check(len(stubs), len(CALLS))
    check(occupied.isdisjoint(stubs), True)
    diagnostic, = literal_index(release)[b"illegal value for nPlayerLives #%d\n\0"]

    def callback(machine, address, _size, _context):
        if address not in stubs:
            return
        name = stubs[address]
        sp = machine.reg_read(ESP)
        x, y = machine.reg_read(EAX), signed(machine.reg_read(EDX))
        extra = 0
        if name == "cansee_":
            args = unpack("<iiii", machine.mem_read(sp + 4, 16))
            log.append((name, signed(x), y, signed(machine.reg_read(EBX)),
                        signed(machine.reg_read(ECX)), *args))
            machine.reg_write(EAX, 0x77aa0000 | visible.pop(0))
            extra = 16
        elif name in ("setview_", "overwritesprite_"):
            extra = 8 if name == "overwritesprite_" else 0
            args = unpack("<ii", machine.mem_read(sp + 4, extra)) if extra else ()
            log.append((name, signed(x), y, signed(machine.reg_read(EBX)),
                        signed(machine.reg_read(ECX)), *args))
        elif name == "MaskStatus_":
            log.append((name,))
        elif name == "GetAngleToSprite_":
            log.append((name, x, y))
            machine.reg_write(EAX, 0x77aa0000 | angles[y])
        elif name == "bail2dos_":
            # Return after recording the diagnostic to check the caller's stack cleanup.
            log.append((name, *unpack("<II", machine.mem_read(sp + 4, 8))))
        elif name in ("lsqrt_", "ksqrt_"):
            log.append((name, x))
            machine.reg_write(EAX, isqrt(x))
        elif name in ("SetHealthFrame_", "SetMagicFrame_", "SetAirFrame_"):
            log.append((name, x) if name == "SetHealthFrame_" else (name,))
        else:
            log.append((name, x, y))
            if name == "GetMyAngle_":
                machine.reg_write(EAX, 603)
        machine.reg_write(EIP, unpack("<I", machine.mem_read(sp, 4))[0])
        machine.reg_write(ESP, sp + 4 + extra)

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

    check_background(invoke, put, log)
    check_wall(invoke, put)
    check_visibility(invoke, put, log, visible)
    check_quake(cpu, names, invoke, put, log)
    check_snake_pool(debug)
    check_snake(cpu, names, invoke, put, log, angles)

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
        print(release, "weapons, movement, targeting and HUD checks passed")
