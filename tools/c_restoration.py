"""Compile and verify byte-identical C restorations against all three releases."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
from struct import pack_into, unpack_from
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
INPUTS = TOOLS / "inputs"
C_SRC = ROOT / "src" / "c"
C_MANIFEST = INPUTS / "c-units.json"

if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from build_powerslave import TARGETS
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object
from watcom_metadata import restored_debug

DEFAULT_WATCOM = Path(r"E:\MyGames\RE\.build-scratch\duke-re-check\tool100")
DEFAULT_DOSBOX = Path(r"E:\MyGames\RE\Fate-RE\tools\inputs\dosbox\DOSBox.exe")
RELEASE_DEFINES = {
    "powerslave-us-retail": ("us", "RELEASE_US"),
    "exhumed-eu-retail": ("eu", "RELEASE_EU"),
    "powerslave-1996-09-24-modified": ("sept", "RELEASE_SEPT"),
}


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def load_manifest(path=C_MANIFEST):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def verify_toolchain(watcom_dir, dosbox_path, manifest):
    pin = manifest["compiler"]
    wcc = Path(watcom_dir) / "BINB" / "wcc386.exe"
    w32 = Path(watcom_dir) / "BIN" / "w32run.exe"
    dosbox = Path(dosbox_path)
    checks = (
        (wcc, pin["wcc386_sha256"], "wcc386.exe"),
        (w32, pin["w32run_sha256"], "w32run.exe"),
        (dosbox, pin["dosbox_sha256"], "DOSBox.exe"),
    )
    for file_path, expected, label in checks:
        if not file_path.is_file():
            raise FileNotFoundError(f"Missing pinned {label}: {file_path}")
        actual = digest(file_path)
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {label}: {actual} != {expected}")
    return wcc, w32, dosbox


def resolve_span_name(unit, release):
    span = unit["span"]
    if isinstance(span, dict):
        if release not in span:
            raise ValueError(f"{unit['name']}: missing span entry for {release}")
        return span[release]
    return span


def has_inline_asm(source_text):
    """Return True if C source contains inline assembly blocks or pragma aux."""
    stripped = re.sub(r"//[^\n]*|/\*.*?\*/", "", source_text, flags=re.S)
    return bool(re.search(r"\b(?:__asm|_asm)\b|#\s*pragma\s+aux\b", stripped))


def compile_targets_for_unit(unit):
    if unit.get("per_release"):
        return [
            (release, f"{unit['name'][:6]}_{tag[0]}", f"/d{macro}")
            for release, (tag, macro) in RELEASE_DEFINES.items()
        ]
    return [(None, unit["name"][:8], "")]


def header_digests():
    return {
        p.name: digest(p)
        for p in sorted(C_SRC.glob("*.h"))
    }


def unit_cache_key(unit, compiler_pin, extra_define=""):
    src_path = C_SRC / unit["source"]
    state = {
        "unit": unit,
        "extra_define": extra_define,
        "source_sha256": digest(src_path),
        "headers": header_digests(),
        "compiler": compiler_pin,
    }
    return sha256(json.dumps(state, sort_keys=True).encode("utf-8")).hexdigest()


def run_dosbox_batch(dosbox, build_dir):
    """Run windowless DOSBox and guarantee process termination before returning."""
    done_file = build_dir / "done.txt"
    if done_file.exists():
        done_file.unlink()
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    proc = subprocess.Popen(
        [str(dosbox), "-conf", str(build_dir / "dosbox.conf"), "-noconsole"],
        cwd=build_dir,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        _, _ = proc.communicate(timeout=120)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    if proc.returncode != 0 or not done_file.is_file():
        raise RuntimeError(f"DOSBox compilation failed (rc={proc.returncode})")


def compile_units(units, build_dir, watcom_dir, dosbox_path, manifest, *, clean=False):
    build_dir = Path(build_dir).resolve()
    if build_dir.parent != (ROOT / "work").resolve() or not re.fullmatch(r"[\w-]+", build_dir.name):
        raise ValueError("C build directory must be a named directory directly under work/")
    if clean and build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)

    prov_path = build_dir / "c-provenance.json"
    prov = json.loads(prov_path.read_text(encoding="utf-8")) if prov_path.is_file() else {}
    pin = manifest["compiler"]
    dirty = []
    obj_map = {}
    for unit in units:
        for release, obj_stem, extra_define in compile_targets_for_unit(unit):
            key = unit_cache_key(unit, pin, extra_define)
            obj = build_dir / f"{obj_stem}.obj"
            obj_map[(unit["name"], release)] = obj
            if prov.get(obj_stem) != key or not obj.is_file():
                dirty.append((unit, obj_stem, extra_define, key))

    if dirty:
        wcc, w32, dosbox = verify_toolchain(watcom_dir, dosbox_path, manifest)
        shutil.copy2(wcc, build_dir / "wcc386.exe")
        shutil.copy2(w32, build_dir / "w32run.exe")
        h_src = Path(watcom_dir) / "H"
        h_dst = build_dir / "H"
        h_dst.mkdir(exist_ok=True)
        for header in ("stdlib.h", "stddef.h", "string.h"):
            if (h_src / header).is_file():
                shutil.copy2(h_src / header, h_dst / header)

        cmds = ["SET INCLUDE=C:\\H"]
        for header in sorted(C_SRC.glob("*.h")):
            shutil.copy2(header, build_dir / header.name)
        for unit, obj_stem, extra_define, _ in dirty:
            src_file = C_SRC / unit["source"]
            shutil.copy2(src_file, build_dir / unit["source"])
            flags = f"{unit['flags']} {extra_define}".strip()
            cmds.append(f"wcc386 {unit['source']} {flags} /fo={obj_stem}.obj > {obj_stem}.log")
        cmds.append("ECHO PASS>done.txt")
        (build_dir / "compile.bat").write_text("\r\n".join(cmds) + "\r\n", encoding="ascii", newline="")
        conf = (
            "[sdl]\nfullscreen=false\noutput=surface\n"
            "[dosbox]\nmemsize=31\n"
            "[cpu]\ncore=dynamic\ncycles=max\n"
            "[mixer]\nnosound=true\n"
            "[midi]\nmpu401=none\n"
            f"[autoexec]\nmount c \"{build_dir}\"\nc:\ncall compile.bat\nexit\n"
        )
        (build_dir / "dosbox.conf").write_text(conf, encoding="ascii")
        run_dosbox_batch(dosbox, build_dir)
        for unit, obj_stem, _, key in dirty:
            obj = build_dir / f"{obj_stem}.obj"
            if not obj.is_file():
                log = (build_dir / f"{obj_stem}.log").read_text(errors="replace")
                raise RuntimeError(f"wcc386 failed for {unit['source']} ({obj_stem}):\n{log}")
            prov[obj_stem] = key
        prov_path.write_text(json.dumps(prov, indent=2) + "\n", encoding="utf-8")

    return obj_map


def link_code_section(obj_bytes, unit, release, target_info, release_spans, debug):
    """Link an OMF CODE section against a specific PowerSlave release."""
    secs, pubs = read_object(obj_bytes)
    code_idx = next(i for i, s in enumerate(secs) if s and s["cls"] == "CODE")
    code = bytearray(secs[code_idx]["data"])
    exts = read_externals(obj_bytes)
    pub_map = {name: off for sec, off, name in pubs if sec == code_idx}

    span_name = resolve_span_name(unit, release)
    if span_name in release_spans and isinstance(release_spans[span_name], list):
        offset, expected_size, expected_sha = release_spans[span_name]
        bindings = {}
        expected_relocs = None
    else:
        span_row = next(s for s in release_spans["extra_sources"] if s["source"] == span_name)
        offset = span_row["offset"]
        expected_size = span_row["size"]
        expected_sha = span_row["sha256"]
        bindings = span_row.get("bindings", {})
        expected_relocs = span_row.get("relocations")

    bss_offsets = {}
    if "bss_order" in unit:
        base_kind = unit.get("bss_base")
        base_addr = target_info[base_kind] if base_kind in target_info else bindings[base_kind]
        for idx, sym in enumerate(unit["bss_order"]):
            bss_offsets[sym] = base_addr + idx * 4

    symbol_map = unit.get("symbol_map", {})
    const_offsets = unit.get("const_offsets", {})
    if release in const_offsets and isinstance(const_offsets[release], dict):
        const_offsets = const_offsets[release]
    debug_globals = {}
    for address, selector, _, _, name in debug.globals:
        debug_globals.setdefault(name.decode("ascii"), set()).add((selector, address))

    reloc_sites = set()
    for fixup in read_fixups(obj_bytes):
        if fixup.segment != code_idx:
            continue
        method, idx = fixup.target
        addend = unpack_from("<i", code, fixup.offset)[0] + fixup.displacement
        if method == 0 and idx == code_idx:
            if fixup.relative:
                pack_into("<i", code, fixup.offset, addend - (fixup.offset + 4))
            else:
                pack_into("<I", code, fixup.offset, (offset + addend) & 0xFFFFFFFF)
                reloc_sites.add(fixup.offset)
            continue
        if method == 0 and secs[idx] and secs[idx]["cls"] == "DATA":
            if str(addend) not in const_offsets:
                raise ValueError(f"{unit['name']} ({release}): unmapped CONST/DATA offset {addend}")
            base = bindings["__nullarea"]
            pack_into("<I", code, fixup.offset, (base + const_offsets[str(addend)]) & 0xFFFFFFFF)
            reloc_sites.add(fixup.offset)
            continue
        if method != 2:
            raise ValueError(f"{unit['name']}: unsupported OMF target method {method} at {fixup.offset:#x}")
        raw_sym = exts[idx]
        sym = symbol_map.get(raw_sym, raw_sym)
        if sym in bss_offsets:
            pack_into("<I", code, fixup.offset, (bss_offsets[sym] + addend) & 0xFFFFFFFF)
            reloc_sites.add(fixup.offset)
        elif sym in pub_map:
            if fixup.relative:
                pack_into("<i", code, fixup.offset, pub_map[sym] + addend - (fixup.offset + 4))
            else:
                pack_into("<I", code, fixup.offset, (offset + pub_map[sym] + addend) & 0xFFFFFFFF)
                reloc_sites.add(fixup.offset)
        elif sym in bindings:
            val = bindings[sym]
            if fixup.relative:
                pack_into("<i", code, fixup.offset, val + addend - (offset + fixup.offset + 4))
            else:
                pack_into("<I", code, fixup.offset, (val + addend) & 0xFFFFFFFF)
                reloc_sites.add(fixup.offset)
        elif sym in debug_globals and len(debug_globals[sym]) == 1:
            sel, addr = next(iter(debug_globals[sym]))
            if fixup.relative:
                if sel != 1:
                    raise ValueError(f"{unit['name']}: relative fixup crosses object for {sym}")
                pack_into("<i", code, fixup.offset, addr + addend - (offset + fixup.offset + 4))
            else:
                pack_into("<I", code, fixup.offset, (addr + addend) & 0xFFFFFFFF)
                reloc_sites.add(fixup.offset)
        else:
            raise ValueError(f"{unit['name']} ({release}): unresolved external symbol {raw_sym!r}")

    if len(code) != expected_size:
        raise ValueError(f"{unit['name']} ({release}): size {len(code)} != expected {expected_size}")
    actual_sha = sha256(code).hexdigest()
    if actual_sha != expected_sha:
        raise ValueError(f"{unit['name']} ({release}): SHA-256 {actual_sha} != expected {expected_sha}")
    if expected_relocs is not None:
        exp_sites = {r[0] for r in expected_relocs}
        if reloc_sites != exp_sites:
            raise ValueError(f"{unit['name']} ({release}): relocation sites {sorted(reloc_sites)} != {sorted(exp_sites)}")
    return bytes(code), expected_size


def release_coverage_row(unit_sizes, total_code_bytes):
    native_c = sum(sz for sz, inline in unit_sizes if not inline)
    inline_c = sum(sz for sz, inline in unit_sizes if inline)
    remaining_asm = total_code_bytes - native_c
    return {
        "units": len(unit_sizes),
        "c_bytes": native_c,
        "inline_asm_bytes": inline_c,
        "remaining_asm_bytes": remaining_asm,
        "code_object_bytes": total_code_bytes,
        "c_percent": 100.0 * native_c / total_code_bytes,
        "remaining_asm_percent": 100.0 * remaining_asm / total_code_bytes,
    }


def verify_c_restoration(build_dir=ROOT / "work" / "c-build", watcom_dir=DEFAULT_WATCOM,
                         dosbox_path=DEFAULT_DOSBOX, *, clean=False):
    manifest = load_manifest()
    units = manifest["units"]
    obj_map = compile_units(units, build_dir, watcom_dir, dosbox_path, manifest, clean=clean)
    spans = json.loads((INPUTS / "source-spans.json").read_text(encoding="utf-8"))
    inline_flags = {
        unit["name"]: has_inline_asm((C_SRC / unit["source"]).read_text(encoding="utf-8"))
        for unit in units
    }
    summary = {}
    for release, _, _, _, _, seed, shared_return in TARGETS:
        target_info = {"seed": seed, "shared_return": shared_return}
        debug = restored_debug(release)
        unit_sizes = []
        for unit in units:
            obj_path = obj_map.get((unit["name"], release)) or obj_map[(unit["name"], None)]
            _, sz = link_code_section(
                obj_path.read_bytes(), unit, release, target_info, spans[release], debug
            )
            unit_sizes.append((sz, inline_flags[unit["name"]]))
        summary[release] = release_coverage_row(unit_sizes, spans[release]["code_object_size"])
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "work" / "c-build")
    parser.add_argument("--watcom", type=Path, default=DEFAULT_WATCOM)
    parser.add_argument("--dosbox", type=Path, default=DEFAULT_DOSBOX)
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args(argv)
    summary = verify_c_restoration(args.build, args.watcom, args.dosbox, clean=args.clean)
    for release, row in summary.items():
        print(
            f"{release}: {row['units']} C units, "
            f"native C {row['c_bytes']}/{row['code_object_bytes']} ({row['c_percent']:.3f}%), "
            f"remaining assembly (incl. inline) {row['remaining_asm_bytes']}/{row['code_object_bytes']} "
            f"({row['remaining_asm_percent']:.3f}%) MATCH"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
