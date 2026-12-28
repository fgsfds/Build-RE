"""Match the Capstone reports against PowerSlave source, symbols and LE records."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import struct
from tempfile import TemporaryDirectory

from build_powerslave import INPUTS, TARGETS, assemble_spans, select_nasm
from c_restoration import loader_records
from le import PAGE
from le_metadata import restored_layout
from watcom_metadata import restored_debug

PLAN = Path(__file__).with_name("capstone_build.json")
MODULES = {"shared/A.OBJ": "a.asm", "shared/ENGINE.OBJ": "engine.c", "shared/CACHE1D.OBJ": "cache1d.c"}
RASTER = "05c6549b14afbd661b05e2f9098417a33a2a9ca82bab7d594f9654999a0658b3"


def symbols(debug):
    result = defaultdict(set)
    for offset, selector, idx, _, label in debug.globals:
        module = PureWindowsPath(debug.modules[idx][1].decode("ascii")).name.lower()
        name = label.decode("ascii").lower()
        result[module, name].add((selector, offset))
        result[None, name].add((selector, offset))
    return result


def symbol(table, module, name):
    values = table.get((module, name.lower()), ())
    if len(values) != 1:
        raise ValueError(f"Missing or ambiguous debug symbol {module}/{name}")
    return next(iter(values))


def locations(plan, table, code_base):
    for source, names in plan["publics"].items():
        for name in names:
            selector, offset = symbol(table, MODULES[source], name)
            if selector != 1:
                raise ValueError("Non-code symbol " + name)
            yield source, name, hex(code_base + offset)


def signature(rows):
    return sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check_field(code, origin, field, module, table, records):
    pos = field["site"]
    site = origin + pos
    dest = field["object"], field["inferred_base"]
    target = field["target"]
    if "external" in target:
        scope = module if target.get("local") else None
        if symbol(table, scope, target["external"]) != dest:
            raise ValueError(f"Wrong debug binding at {site:#x}")
    elif module == "a.asm":
        if target["segment"] != 1 or symbol(table, module, "sethlinesizes_") != dest:
            raise ValueError("Wrong raster self-reference")
    elif (module, target["name"], dest[0]) != ("engine.c", "CONST", 3):
        raise ValueError("Unexpected segment reference")
    value = field["offset"]
    if (dest[1] + field["addend"]) & 0xffffffff != value:
        raise ValueError("Operand base and addend differ")
    if field["relative"]:
        if dest[0] != 1 or site in records:
            raise ValueError("Unexpected LE record on relative operand")
        value = (value - site - 4) & 0xffffffff
    else:
        # Crossing records must cover both pages, in their original order.
        flags = 16 if value > 65535 else 0
        expected = [(7, flags, dest[0], value, page) for page in range(site//PAGE, (site+3)//PAGE+1)]
        if records.pop(site, []) != expected:
            raise ValueError(f"Missing or different LE record at {site:#x}")
    if struct.unpack_from("<I", code, pos)[0] != value:
        raise ValueError(f"Wrong source operand at {site:#x}")
    # The assembler stores displacements in FIXUPP. WCC uses LEDATA.
    addend = 0 if module == "a.asm" else field["addend"]
    struct.pack_into("<I", code, pos, addend & 0xffffffff)


def compare(release, plan, entry, report, spans, scratch):
    code_base = restored_layout(release).image.objects[0][1]
    table = symbols(restored_debug(release))
    matches = report["matches"]
    if (report["status"] != "candidate_only" or report["image_sha256"] != entry["sha256"]
            or signature(matches) != entry["expected"]["bindings_sha256"]
            or [(r["source"], r["public"], r["address"]) for r in matches] != list(locations(plan, table, code_base))):
        raise ValueError("Wrong candidate report or public placement for " + release)
    selected = {}
    for name in MODULES.values():
        _, start = symbol(table, name, {"engine.c": "wallfront_", "cache1d.c": "initcache_",
                                        "a.asm": "sethlinesizes_"}[name])
        selected[name], = [s for s in spans if s["offset"] <= start < s["offset"]+s["size"]]
    compiled = {}
    for span, data in assemble_spans(select_nasm(), scratch, selected.values()):
        if len(data) != span["size"] or sha256(data).hexdigest() != span["sha256"]:
            raise ValueError("Unexpected source module " + span["source"])
        compiled[span["source"]] = data
    fixups = defaultdict(list)
    for site, *record in loader_records(release):
        fixups[site].append(tuple(record))
    raster = bytearray()
    for row in matches:
        module = MODULES[row["source"]]
        span = selected[module]
        start = int(row["address"], 0) - code_base
        off = start - span["offset"]
        end = start + row["size"]
        if not 0 <= off <= span["size"] - row["size"]:
            raise ValueError("Public outside its original module")
        code = bytearray(compiled[span["source"]][off:off+row["size"]])
        records = {s: fixups[s] for s in range(start-3, end) if s in fixups}
        for field in row["fields"]:
            check_field(code, start, field, module, table, records)
        if records or sha256(code).hexdigest() != row["unbound"]:
            raise ValueError("Original bytes or LE records differ for " + row["public"])
        if module == "a.asm":
            if row["start"] != len(raster) or off != len(raster):
                raise ValueError("Non-contiguous raster spans")
            raster.extend(code)
    slope = symbol(table, "a.asm", "setupslopevlin_")
    if (len(raster) != 3361 or sha256(raster).hexdigest() != RASTER
            or slope != (1, selected["a.asm"]["offset"] + len(raster))
            or selected["a.asm"]["size"] - len(raster) != 96):
        raise ValueError("Wrong slope boundary or raster CODE")
    print(release, len(matches), "entries,", sum(len(r["fields"]) for r in matches),
          "operands, entire earlier raster CODE matched")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path)
    args = parser.parse_args()
    plan = json.loads(PLAN.read_bytes())
    spans = json.loads((INPUTS / "source-spans.json").read_bytes())
    for release, _, _, _, digest, *_ in TARGETS:
        (key, entry), = [(k, e) for k, e in plan["images"].items() if e["sha256"] == digest]
        report = json.loads((args.reports / (key + ".json")).read_bytes())
        with TemporaryDirectory(prefix="capstone-", dir=args.reports) as scratch:
            compare(release, plan, entry, report, spans[release]["extra_sources"], Path(scratch).resolve())


if __name__ == "__main__":
    main()
