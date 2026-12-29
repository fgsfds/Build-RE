"""Compare the three pinned DOS executables using their LE and Watcom metadata."""
import argparse
from itertools import combinations
import json
from pathlib import Path, PureWindowsPath

from build_powerslave import INPUTS, TARGETS, verify
from le import read_image
from watcom_debug import read_debug

MODULES = ("ruins.c", "init.c", "move.c", "player.c", "object.c", "input.c",
           "net.c", "serial.c", "cdaudio.c", "engine.c")


def inspect(references, target, stub):
    release, name, size, crc, sha, _, _ = target
    original = (references / release / name).read_bytes()
    verify(original, size, crc, sha, release)
    image = read_image(original, stub)
    debug = read_debug(image.debug)
    code = {}
    for _, selector, _, ranges in debug.segments:
        if selector != 1:
            continue
        for count, module in ranges:
            path = PureWindowsPath(debug.modules[module][1].decode("ascii"))
            if path.name in MODULES and (path.parent.name.upper() == "PS" or path.drive == "D:"):
                code[path.name] = code.get(path.name, 0) + count
    symbols = {
        name.decode("ascii") for _, _, module, kind, name in debug.globals
        if kind & 4 and debug.modules[module][1].startswith(b"C:\\PS\\")
    }
    summary = {
        "file_bytes": len(original),
        "code_object_bytes": image.objects[0][0],
        "secondary_object_bytes": image.objects[1][0],
        "data_object_in_memory": image.objects[2][0],
        "file_pages": sum(obj[4] for obj in image.objects),
        "loader_relocation_records": sum(map(len, image.fixup_pages)),
        "payload_offset": hex(image.payload_offset),
        "watcom_debug_bytes": len(image.debug),
        "selected_module_code_bytes": code,
    }
    return release, summary, symbols


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("references", type=Path)
    args = parser.parse_args()
    stub = (INPUTS / "dos-stub.bin").read_bytes()
    builds = [inspect(args.references, target, stub) for target in (TARGETS[2], *TARGETS[:2])]
    comparisons = {}
    for (left, _, old), (right, _, new) in combinations(builds, 2):
        comparisons[f"{left} to {right}"] = {
            "new_names": sorted(new - old), "removed_names": sorted(old - new),
        }
    print(json.dumps({"builds": {release: summary for release, summary, _ in builds},
                      "game_code_symbol_changes": comparisons}, indent=2))


if __name__ == "__main__":
    main()
