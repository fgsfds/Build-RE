"""Run the opt-in, pinned DOS/4G subsystem tests in fresh staging directories."""
import argparse
import json
from pathlib import Path
import re
import shutil
from struct import unpack_from

from c_restoration import (
    DEFAULT_DOSBOX, DEFAULT_WATCOM, compiler_slot, digest, load_manifest,
    run_dosbox_batch, verify_toolchain,
)
from check_conventional import PLAN, stage_build
from le import read_image
from wlink_verification import contributions, map_publics, native_records, require, verify_object


CRT = {
    "LIB386/DOS/clib3r.lib": "6f250d0e791ba05c6857d57de1ac5e65b6a5db7cb390a7e8f48035e5a4bd4363",
}
STDIO = {
    "H/stdio.h": "de275400f58feb96f19a1cd313f6906d7a3c849b9c2cfcba0fd7d619c341d6d1",
}
TASM_PIN = "80534cd6a1e2c2b4376ae3f21954c6dbfa77a6998d5e0bf8b8bee6153f3174ea"
# Target, test log stem and return marker are fixed here. No arbitrary DOS command.
TESTS = {
    "settings": ("cfgtest", "DOS settings, key overrides and serial defaults passed",
                 "48a76d0f6ab2dab073319263e6f0d963ed0f994fd8610de1495d3c77e67cc009"),
    "setsept": ("cfgtest", "DOS settings, key overrides and serial defaults passed",
                "3c64bbead20d63f4a33c122de3d05b2cbe2b164994c4840b57fc1de2e5d9ec79"),
    "controls": ("ktest", "MACT keyboard, buttons, menu and sticks passed",
                 "c4d8ad0f9fd99090bf59a72ff534c5dafbf1287bd89f9961bdd8b31be8b2563f"),
    "scripts": ("sctest", "Adding TEST.WAD.\n    Adding single file SINGLE.DAT.\n"
                "Wad: Wad Manager Started NUMLUMPS=2\n"
                "MACT zone, random, archive, script and file checks passed",
                "5619c95a9df50e8920408c2fd24b6bfcb79a5281342f059ca91c714db375485b"),
    "files": ("fdtest", "DOS descriptors and 3 stream reads passed",
              "e4b6bcbb0a3f03bb4e6f15dc52b10370c699697404030fb2023093cba16bfb09"),
    "files_e": ("fdtest", "DOS descriptors and 3 stream reads passed",
                "54b5b8b85c445f108604d13c21d58c8640b42be4b600bc171ed557dd44b60b00"),
    "streams": ("iotest", "Stream opening, closing and slot reuse passed",
                "42c1cc9a5c6a2acf0159d531cc9340ee1368386c8aa1e0bcb94828f75dac96e8"),
    "streame": ("iotest", "Stream opening, closing and slot reuse passed",
                "2746b213fbbc83c6727de818f1298b2629c239a6f482604185bd007c59a0f60e"),
    "texts": ("texttest", "Integer conversion, string comparison and tokenization passed",
              "b7bb260815482be520453c4f41ebd0837bd1ee0365c980ace68ea03cc87219f9"),
    "texts_e": ("texttest", "Integer conversion, string comparison and tokenization passed",
                "4b20c20e44602e8b2db413f296c36fcf675d3e34f6961b3b29250a59d301f214"),
    "calendar": ("timetest", "Calendar, clock and daylight rules passed",
                 "4783635ca5ab9c18e18d538a982562d273fcf876980b1a716a3f267eb302e6cb"),
    "calend_e": ("timetest", "Calendar, clock and daylight rules passed",
                 "077c49db53cba2733bb359e3a3b409a5afe19c59f2662615568f54e979959aae"),
    "automap": ("mtest", "Map visibility, projection and markers passed",
                "184a64de9d7bcfaf761b86876e361931f7d89e20df6778091c1823fde953ac8e"),
    "mapsept": ("mtest", "Map visibility, projection and markers passed",
                "018c15d49dfb9379cfabd93b0e4246471c6ed1e18cae6cae2ed9a3a84acedbcc"),
    "frames": ("sqtest", "Sequence loading, drawing, shadows and sound passed",
               "70e9350abf5dd3a0bd183e20539c615aa31781c13a039ce7a6799047e12c7bb5"),
    "packets": ("pkttest", "Input, packets and recording passed",
                "e20a2d974358680c40ca5f7d2ad882647948ab480b72c7a63e7731d9972c3dc8"),
    "pkteu": ("pkttest", "Input, packets and recording passed",
              "245877790adeaa8da271c1ca451a066bd49fc486bde661b930227c1fbc07b74f"),
    "pktsept": ("pkttest", "Input, packets and recording passed",
                "315a560bee9df0a1d65345a1f7f1783158e54390b992fa392f32a525d8660643"),
    "bubbles": ("bubtest", "Bubble allocation, motion and machines passed",
                "b4cd2fbf388a6efa1ee1e661811a39f7c4b1ad4c766e10052c42ac45ba52c301"),
    "bubsept": ("bubtest", "Bubble allocation, motion and machines passed",
                "4d9952a7d63f0cef72ce49500e95101ef56f0b74178ee476aa46b225363e6aa3"),
    "events": ("evtest", "Switches, run lists and radial damage passed",
               "9775e4c606f52145f143ab9d2a464fffbc2af2438edeb52e9a194420e5d83710"),
    "evsept": ("evtest", "Switches, run lists and radial damage passed",
               "71ed6645cc1d0ea1f6f0288375ac6396552ba0534af0e43bcffc73b1c95ad785"),
    "cdus": ("cdtest", "CD positions, offline state and track bounds passed",
             "6a02f864d84aebe72d09425f5da5b566f0a494fedd2b35e650a5bc1b088b7811"),
    "cdeu": ("cdtest", "CD positions, offline state and track bounds passed",
             "efd2188d7715725d2bbb90ce1174acf41625feab35aea88eb3c35475ee7a8da4"),
    "cdsept": ("cdtest", "CD positions, offline state and track bounds passed",
               "83895892d2029cf6a6b0d789bf84dac672a9a5bbb615129b94230a9a87d6f885"),
    "objects": ("objtest", "Object pools, sector movement and triggers passed",
                "966f0886d4a0673f9d50b38574d9fd2e6d6953b3bffec1a0bcc4de70135fec9b"),
    "objsept": ("objtest", "Object pools, sector movement and triggers passed",
                "d8af5e30ecd9ca9394474fa506fb91f1b3d432802ca8f6d8bfe54124be7b37a2"),
    "engine": ("btest", "Build geometry, tiles, display and rasterizer passed",
               "10dffc18152f05fd78a36eea9bc42b853ef4462ebcb90e0a01f44c54813e6fd4"),
    "engine_e": ("btest", "Build geometry, tiles, display and rasterizer passed",
                 "b130b09640f25a87c115a6a105cd9a0f4c03ca73928e705743588413a8c0eee3"),
    "grenades": ("grentest", "Grenade pool, throws, fuses and explosions passed",
                 "470937da720a55deb095cb9b51a12b04631342cb99626dbf7d824ca50200dc84"),
    "grensept": ("grentest", "Grenade pool, throws, fuses and explosions passed",
                 "404e2137fec7dc612642944afee26486e899b1aa1c564506326df3a810408a2e"),
    "creature": ("crtest", "Spider, lava, debris, rat spawning and food tests passed",
                 "26455606d087c4f8f962328f957c168e8a3a34c571dbe1459d3ea9ab02550493"),
    "crsept": ("crtest", "Spider, lava, debris, rat spawning and food tests passed",
               "3f194b3e36d5772ad7af0dfe0db8be9d4113fdb94d687c5c853ffedc1614a05e"),
    "spawns": ("spawntst", "Enemy pools, 285 spawns, roach movement and soul tests passed",
               "3fb1d508122d4fd99969829647d3fc927b85c040969931e2be7ec54be966238b"),
    "spwnsept": ("spawntst", "Enemy pools, 285 spawns, roach movement and soul tests passed",
                 "1c3dd95da3de6511bba3e97c6864415510ed5eddd4ee38c50192970548135ba2"),
    "hud": ("hudtest", "HUD mask, animations, inventory, counter and scoreboard checks passed",
            "08ec46d2e796f61efbe301945e9ad559f68db973bc8e97c20b4eeabac1225064"),
    "hudeu": ("hudtest", "HUD mask, animations, inventory, counter and scoreboard checks passed",
              "c861c8b25fe6ebd10799efd8c2138e6b0149e6aa0f8510322c47f2f357016e24"),
    "hudsept": ("hudtest", "HUD mask, animations, inventory, counter and scoreboard checks passed",
                "81d40794081676bdc0c56b9d016c9893d2925e789d57450c01aab7b4899c87c5"),
    "flying": ("flytest", "Wasp and queen spawning, eggs, tail and flight checks passed",
               "8734b2cd58f6dcfa53da739f3de0aa9be0376a79e08b05bb4da68d0e292420d1"),
    "flysept": ("flytest", "Wasp and queen spawning, eggs, tail and flight checks passed",
                "11365ef4ebd2fceef972a7d4cf77ca7d30023d29b32f2de3ded0eadc485ac33b"),
    "actors": ("acttest", "Mummy revival, fish spawning, combat and limb tests passed",
                "737442047d689d11d785c8ba1c765349914010436d4d0f07165994af664044df"),
    "actsept": ("acttest", "Mummy revival, fish spawning, combat and limb tests passed",
                 "a1dab72c0f100527492c91af5498ebc9a5bc2c7b6152f02dbc8db883d071417c"),
    "ailtrace": ("atrtest", "Miles tracing, sample buffers and sequence position passed",
                 "2b3a04b9d52c669ebb08ee7688f7624328153f67bb25a4fcca88939f50a3c523"),
    "xmidi": ("xmitest", "XMIDI controller and driver state passed",
              "b05449c4877687260b8e5946c615bc7ef67499e684f9b82e2581eb751f73dd9c"),
    "hmi": ("hmitest", "HMI configuration passed",
            "e2c869d08293ac0bd40ed01e1abe616446ff3597baa530920548185ed5d69ecf"),
    "cache": ("ctest", "Cache wrap and locks passed",
              "b3af743c577992975cc0732267dc7205eceafa4898b7b86f0117a4bf72c161ed"),
    "replay": ("rtest", "Recording and save round trip passed",
               "be2f1e0109ef135084e9db30eea49d6630e3a4c5d8f01ce1d7d9a442e368e8f7"),
    "color": ("coltest", "RGB lookup and weights passed",
              "b14ef2afe1df0a23c4aba585ae1306e100965b0efbfb75568c19f3d6f52d4649"),
}


def read_test_image(stage, name):
    data = (stage / f"{name}.exe").read_bytes()
    start = unpack_from("<I", data, 60)[0]
    image = read_image(data, data[:start], object_count=2)
    text = (stage / f"{name}.map").read_text()
    symbols = map_publics(text)
    require("Module: clib3r.lib(cstrt386)" in text, "Missing Watcom startup")
    entry, ip, stack, sp = unpack_from("<IIII", data, start + 24)
    require((entry, ip) == symbols["_cstart_"] and entry == 1, "Wrong startup entry")
    require(stack == 2 and sp == image.objects[1][0], "Wrong stack pointer")
    stacks = re.findall(r"^STACK\s+STACK\s+DGROUP\s+0002:([0-9a-f]+)\s+([0-9a-f]+)\s*$", text, re.M)
    require(len(stacks) == 1 and int(stacks[0][1], 16) == 4096
            and int(stacks[0][0], 16) + 4096 == sp, "Wrong stack allocation")
    return image, text, symbols


def check_archive(text, library, members):
    prefix = f"Module: {library}("
    actual = [line for line in text.splitlines() if line.startswith(prefix)]
    expected = [f"{prefix}C:\\{name}.c)" for name in members]
    require(actual == expected, f"Wrong archive members or order in {library}")


def check_alignment(image, previous, following, alignment):
    """Only the shortest zero-filled gap may separate the two CODE contributions."""
    obj, start, size = previous["_TEXT"]
    end = start + size
    other, at, _ = following["_TEXT"]
    require(alignment in (1, 16), "Unsupported CODE alignment")
    padding = -end % alignment
    require(obj == other == 1 and at == end + padding, "Wrong CODE order or alignment")
    if padding:
        require(image.payload[end:at] == bytes(padding) and not native_records(image, end, padding),
                "Nonzero CODE padding or unexpected relocation")


def ordered_modules(stage, image, text, symbols, names, *, alignment=1, stems=None):
    """Verify each complete C contribution and its placement in link order."""
    modules = {}
    previous = None
    for name in names:
        stem = stems.get(name, name) if stems else name
        blob = (stage / f"{stem}.obj").read_bytes()
        parts = contributions(text, name + ".c")
        verify_object(image, symbols, parts, blob)
        obj, start, _ = parts["_TEXT"]
        require(obj == 1 and alignment in (1, 16) and start % alignment == 0,
                f"Wrong CODE placement at {name}")
        if previous is not None:
            check_alignment(image, previous, parts, alignment)
        previous = parts
        modules[name] = blob, parts
    return modules


def run_test(stage, dosbox, name):
    """Only run the checked test program and extender inside a new directory."""
    log, expected, program = TESTS[name]
    run = stage / "test"
    run.mkdir()
    extender = json.loads((PLAN / "tools.json").read_bytes())["BIN/dos4gw.exe"]
    for file, pin in ((f"{name}.exe", program), ("dos4gw.exe", extender)):
        shutil.copyfile(stage / file, run / file)
        require(digest(run / file) == pin, f"Unexpected {file}")
    (run / "compile.bat").write_text(
        f"@echo off\necho {log.upper()}>active.txt\n{name}.exe >{log}.log\nif errorlevel 1 goto failed\n"
        "echo PASS>done.txt\ngoto done\n:failed\necho FAIL>done.txt\n:done\n",
        encoding="ascii", newline="\r\n",
    )
    with compiler_slot():
        run_dosbox_batch(dosbox, run)
    require((run / f"{log}.log").read_text().strip() == expected, f"Missing {name} completion message")
    print(expected)
    return run


def check_program(name, description, sources, check, *, extra_files=(), pins=None,
                  outputs=None, tasm=False, variants=None):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--watcom", type=Path, default=DEFAULT_WATCOM)
    parser.add_argument("--dosbox", type=Path, default=DEFAULT_DOSBOX)
    parser.add_argument("--run-test", action="store_true", help="Run the isolated test after verification")
    if tasm:
        parser.add_argument("--tasm", type=Path, help="Path to Turbo Assembler 3.1 TASM.EXE")
    if variants:
        parser.add_argument("--target", choices=(name, *variants), default=name)
    args = parser.parse_args()
    if variants and args.target != name:
        name = args.target
        check = variants[name]
    if isinstance(sources, dict):
        sources = sources[name]
    log_name, _, image_pin = TESTS[name]
    stage = args.build.resolve()
    plan = (f"{log_name}.c", f"{name}.lnk", *extra_files)
    inputs = {**CRT, **(pins or {})}
    if tasm:
        assembler = (args.tasm or args.watcom / "BINB" / "tasm.exe").resolve()
        require(assembler.name.lower() == "tasm.exe", "Expected TASM.EXE")
        inputs[assembler] = TASM_PIN
    log = stage_build(stage, args.watcom, args.dosbox, name, sources, plan, inputs)
    if tasm:
        expected = sum(file.endswith(".asm") for file in extra_files)
        require(log.count("Turbo Assembler  Version 3.1") == expected
                and log.count("Warning messages:  None") == expected
                and log.count("Error messages:    None") == expected, "Unclean TASM build")
    count = 1 + sum(file.endswith(".c") for file in (*sources, *extra_files))
    require(log.count("0 warnings, 0 errors") == count and "WATCOM Linker Version 10.0" in log
            and "Warning(" not in log, f"Expected {count} clean compiles and a clean Watcom 10.0 link")
    check(stage)
    require(digest(stage / f"{name}.exe") == image_pin, f"Unexpected complete {name} test image")
    print(f"{name} test SHA-256 {image_pin}")
    if args.run_test:
        _, _, runner = verify_toolchain(args.watcom, args.dosbox, load_manifest())
        run = run_test(stage, runner, name)
        if outputs is not None:
            outputs(run)
