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
import tempfile

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
INPUTS = TOOLS / "inputs"
C_SRC = ROOT / "src" / "c"
C_MANIFEST = INPUTS / "c-units.json"

if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from build_powerslave import TARGETS, assemble, select_nasm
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
        for header in ("i86.h", "dos.h", "conio.h", "stdarg.h", "stdlib.h", "stddef.h", "string.h"):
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


def resolve_functions_for_release(unit, release):
    """Return the selected function list for a release, or None for whole-unit mode."""
    fns = unit.get("functions")
    if fns is None:
        return None
    if isinstance(fns, dict):
        return fns.get(release)
    return fns


def _resolve_span_and_tables(unit, release, target_info, release_spans, debug, secs, code_idx, pubs):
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

    return {
        "span_name": span_name,
        "offset": offset,
        "expected_size": expected_size,
        "expected_sha": expected_sha,
        "bindings": bindings,
        "expected_relocs": expected_relocs,
        "bss_offsets": bss_offsets,
        "symbol_map": symbol_map,
        "const_offsets": const_offsets,
        "debug_globals": debug_globals,
        "pub_map": {name: off for sec, off, name in pubs if sec == code_idx},
    }


def _apply_code_fixup(code, fixup, code_idx, secs, offset, tables, exts, unit_name, release,
                      reloc_sites, *, slice_shift=0, reloc_offset=None, got_pub_to_ref=None):
    """Apply a single OMF CODE fixup; slice_shift maps .obj offset -> reference offset."""
    method, idx = fixup.target
    addend = unpack_from("<i", code, fixup.offset)[0] + fixup.displacement
    site = fixup.offset if reloc_offset is None else reloc_offset
    pc = offset + site + 4
    if method == 0 and idx == code_idx:
        if fixup.relative:
            target_off = got_pub_to_ref[addend] if got_pub_to_ref and addend in got_pub_to_ref else (addend + slice_shift)
            pack_into("<i", code, fixup.offset, (offset + target_off) - pc)
        else:
            pack_into("<I", code, fixup.offset, (offset + addend + slice_shift) & 0xFFFFFFFF)
            reloc_sites.add(site)
        return
    if method == 0 and secs[idx] and secs[idx]["cls"] == "DATA":
        if str(addend) not in tables["const_offsets"]:
            raise ValueError(f"{unit_name} ({release}): unmapped CONST/DATA offset {addend}")
        base = tables["bindings"]["__nullarea"]
        pack_into("<I", code, fixup.offset, (base + tables["const_offsets"][str(addend)]) & 0xFFFFFFFF)
        reloc_sites.add(site)
        return
    if method != 2:
        raise ValueError(f"{unit_name}: unsupported OMF target method {method} at {fixup.offset:#x}")
    raw_sym = exts[idx]
    sym = tables["symbol_map"].get(raw_sym, raw_sym)
    if sym in tables["bss_offsets"]:
        pack_into("<I", code, fixup.offset, (tables["bss_offsets"][sym] + addend) & 0xFFFFFFFF)
        reloc_sites.add(site)
    elif sym in tables["pub_map"]:
        target = offset + tables["pub_map"][sym] + addend
        if fixup.relative:
            pack_into("<i", code, fixup.offset, target - pc)
        else:
            pack_into("<I", code, fixup.offset, target & 0xFFFFFFFF)
            reloc_sites.add(site)
    elif sym in tables["bindings"]:
        val = tables["bindings"][sym]
        if fixup.relative:
            pack_into("<i", code, fixup.offset, val + addend - pc)
        else:
            pack_into("<I", code, fixup.offset, (val + addend) & 0xFFFFFFFF)
            reloc_sites.add(site)
    elif sym in tables["debug_globals"] and len(tables["debug_globals"][sym]) == 1:
        sel, addr = next(iter(tables["debug_globals"][sym]))
        if fixup.relative:
            if sel != 1:
                raise ValueError(f"{unit_name}: relative fixup crosses object for {sym}")
            pack_into("<i", code, fixup.offset, addr + addend - pc)
        else:
            pack_into("<I", code, fixup.offset, (addr + addend) & 0xFFFFFFFF)
            reloc_sites.add(site)
    else:
        raise ValueError(f"{unit_name} ({release}): unresolved external symbol {raw_sym!r}")


def _next_boundary(pubs_sorted, start_off, total_len):
    return next((off for off, _ in pubs_sorted if off > start_off), total_len)


_WATCOM_ALIGN_NOPS = (
    b"\x8d\x80\x00\x00\x00\x00",  # lea eax, [eax+0] (disp32)
    b"\x8d\x92\x00\x00\x00\x00",  # lea edx, [edx+0] (disp32)
    b"\x8d\xb6\x00\x00\x00\x00",  # lea esi, [esi+0] (disp32)
    b"\x8d\x44\x20\x00",          # lea eax, [eax+0] (SIB)
    b"\x8d\x54\x22\x00",          # lea edx, [edx+0] (SIB)
    b"\x8d\x40\x00",              # lea eax, [eax+0]
    b"\x8d\x52\x00",              # lea edx, [edx+0]
    b"\x8d\x76\x00",              # lea esi, [esi+0]
    b"\x89\xc0",                  # mov eax, eax
    b"\x8b\xc0",                  # mov eax, eax
    b"\x8b\xd2",                  # mov edx, edx
    b"\x8b\xdb",                  # mov ebx, ebx
    b"\x90",                      # nop
)


def _strip_watcom_align_pad(data, *, allow_zero_tail=False):
    """Strip Watcom inter-function NOP-alignment pad (<16 bytes) or final zero-fill."""
    if allow_zero_tail:
        stripped = data.rstrip(b"\x00")
        if 0 < len(data) - len(stripped) < 16:
            return stripped
    stripped_bytes = 0
    while stripped_bytes < 16:
        matched = False
        for nop in _WATCOM_ALIGN_NOPS:
            if data.endswith(nop) and stripped_bytes + len(nop) < 16:
                data = data[: -len(nop)]
                stripped_bytes += len(nop)
                matched = True
                break
        if not matched:
            break
    return data


def link_code_functions(obj_bytes, unit, release, target_info, release_spans, debug,
                        selected_fns, *, scratch=None, nasm=None):
    """Link and verify a subset of functions in a unit against the assembled reference."""
    secs, pubs = read_object(obj_bytes)
    code_idx = next(i for i, s in enumerate(secs) if s and s["cls"] == "CODE")
    code = bytearray(secs[code_idx]["data"])
    exts = read_externals(obj_bytes)
    tables = _resolve_span_and_tables(unit, release, target_info, release_spans, debug, secs, code_idx, pubs)

    offset = tables["offset"]
    expected_size = tables["expected_size"]
    ref_pubs = sorted(
        (addr - offset, name.decode("ascii"))
        for addr, sel, _, _, name in debug.globals
        if sel == 1 and offset <= addr < offset + expected_size
    )
    ref_pub_map = {name: off for off, name in ref_pubs}
    tables["pub_map"] = ref_pub_map
    got_pubs = sorted((off, name) for sec, off, name in pubs if sec == code_idx)
    got_pub_map = {name: off for off, name in got_pubs}
    got_pub_to_ref = {off: ref_pub_map[name] for off, name in got_pubs if name in ref_pub_map}

    if nasm is None:
        nasm = select_nasm()
    if scratch is None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            ref_code = assemble(nasm, Path(tmp_dir), tables["span_name"], **tables["bindings"])
    else:
        ref_code = assemble(nasm, scratch, tables["span_name"], **tables["bindings"])

    fixups = [f for f in read_fixups(obj_bytes) if f.segment == code_idx]
    matched = bytearray()
    for fn in selected_fns:
        if fn not in ref_pub_map or fn not in got_pub_map:
            raise ValueError(f"{unit['name']} ({release}): missing function {fn}")
        ref_start = ref_pub_map[fn]
        ref_end = _next_boundary(ref_pubs, ref_start, expected_size)
        got_start = got_pub_map[fn]
        got_end = _next_boundary(got_pubs, got_start, len(code))
        slice_shift = ref_start - got_start

        reloc_sites = set()
        for fixup in fixups:
            if got_start <= fixup.offset < got_end:
                _apply_code_fixup(
                    code, fixup, code_idx, secs, offset, tables, exts, unit["name"], release,
                    reloc_sites, slice_shift=slice_shift, reloc_offset=fixup.offset - got_start + ref_start,
                    got_pub_to_ref=got_pub_to_ref,
                )

        got_slice = bytes(code[got_start:got_end])
        ref_slice = ref_code[ref_start:ref_end]
        if len(got_slice) != len(ref_slice):
            got_trimmed = _strip_watcom_align_pad(got_slice)
            ref_trimmed = _strip_watcom_align_pad(
                ref_slice, allow_zero_tail=(ref_end == expected_size)
            )
            if len(got_trimmed) == len(ref_trimmed):
                got_slice = got_trimmed
                ref_slice = ref_trimmed
            else:
                raise ValueError(
                    f"{unit['name']} ({release}) {fn}: size {len(got_slice)} != expected {len(ref_slice)}"
                )
        if got_slice != ref_slice:
            diff_off = next(i for i, (a, b) in enumerate(zip(got_slice, ref_slice)) if a != b)
            raise ValueError(
                f"{unit['name']} ({release}) {fn}: byte mismatch at +{diff_off:#x} "
                f"(got {got_slice[diff_off]:#04x} != ref {ref_slice[diff_off]:#04x})"
            )
        if tables["expected_relocs"] is not None:
            exp_sites = {
                r[0] for r in tables["expected_relocs"]
                if ref_start <= r[0] < ref_start + len(ref_slice)
            }
            if reloc_sites != exp_sites:
                raise ValueError(
                    f"{unit['name']} ({release}) {fn}: relocation sites {sorted(reloc_sites)} != {sorted(exp_sites)}"
                )
        matched.extend(got_slice)
    return bytes(matched), len(matched)


def link_code_section(obj_bytes, unit, release, target_info, release_spans, debug, *, scratch=None, nasm=None):
    selected_fns = resolve_functions_for_release(unit, release)
    if selected_fns is not None:
        return link_code_functions(
            obj_bytes, unit, release, target_info, release_spans, debug,
            selected_fns, scratch=scratch, nasm=nasm,
        )

    secs, pubs = read_object(obj_bytes)
    code_idx = next(i for i, s in enumerate(secs) if s and s["cls"] == "CODE")
    code = bytearray(secs[code_idx]["data"])
    exts = read_externals(obj_bytes)
    tables = _resolve_span_and_tables(unit, release, target_info, release_spans, debug, secs, code_idx, pubs)

    offset = tables["offset"]
    expected_size = tables["expected_size"]
    expected_sha = tables["expected_sha"]
    expected_relocs = tables["expected_relocs"]

    reloc_sites = set()
    for fixup in read_fixups(obj_bytes):
        if fixup.segment != code_idx:
            continue
        _apply_code_fixup(
            code, fixup, code_idx, secs, offset, tables, exts, unit["name"], release, reloc_sites
        )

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
    nasm = select_nasm()
    with tempfile.TemporaryDirectory() as tmp_dir:
        scratch = Path(tmp_dir)
        for release, _, _, _, _, seed, shared_return in TARGETS:
            target_info = {"seed": seed, "shared_return": shared_return}
            debug = restored_debug(release)
            unit_sizes = []
            for unit in units:
                obj_path = obj_map.get((unit["name"], release)) or obj_map[(unit["name"], None)]
                _, sz = link_code_section(
                    obj_path.read_bytes(), unit, release, target_info, spans[release], debug,
                    scratch=scratch, nasm=nasm,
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
