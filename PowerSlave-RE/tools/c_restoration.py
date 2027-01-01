"""Compile and verify byte-identical C restorations against all three releases."""
import argparse
from bisect import bisect_left
from contextlib import contextmanager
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

from build_powerslave import TARGETS, assemble, assemble_spans, select_nasm
import audio_random_data
import c_inline
import c_shared_returns
from c_inline import has_inline_asm
from c_literals import module_at, ordered_literals, resolve_literal
from c_storage import callback_targets, data_targets, verify_storage, verify_table
import hmi_debug
from le import PAGE
from le_metadata import STUB_SIZE, restored_layout
from omf_fixups import read_externals, read_fixups
from omf_sections import read_object
from source_modules import module_data_ranges
from watcom_metadata import restored_debug

DEFAULT_WATCOM = Path(r"E:\MyGames\RE\.build-scratch\duke-re-check\tool100")
DEFAULT_DOSBOX = ROOT / "work" / "dosbox-staging" / "dosbox.exe"
SYSTEM_HEADERS = ("i86.h", "dos.h", "conio.h", "stdarg.h", "stdlib.h", "stddef.h",
                  "string.h", "stdio.h", "time.h", "malloc.h")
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
    dosbox = Path(dosbox_path).resolve()
    checks = (
        (wcc, pin["wcc386_sha256"], "wcc386.exe"),
        (w32, pin["w32run_sha256"], "w32run.exe"),
        (dosbox, pin["dosbox_staging_sha256"], "DOSBox Staging"),
    )
    for file_path, expected, label in checks:
        if not file_path.is_file():
            raise FileNotFoundError(f"Missing pinned {label}: {file_path}")
        actual = digest(file_path)
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {label}: {actual} != {expected}")
    return wcc, w32, dosbox


def unit_releases(unit):
    """A release restriction must be explicit and agree with every span."""
    if "verified_releases" not in unit:
        return tuple(RELEASE_DEFINES)
    releases = unit["verified_releases"]
    spans = unit.get("span")
    if (not isinstance(releases, list) or not releases
            or any(not isinstance(r, str) or r not in RELEASE_DEFINES for r in releases)
            or len(releases) != len(set(releases))
            or not isinstance(spans, dict) or set(spans) != set(releases)):
        raise ValueError(f"{unit['name']}: invalid verified releases or span keys")
    if isinstance(unit.get("functions"), dict) and not set(unit["functions"]) <= set(releases):
        raise ValueError(f"{unit['name']}: selected functions outside verified releases")
    return tuple(r for r in RELEASE_DEFINES if r in releases)


def resolve_span_name(unit, release):
    span = unit["span"]
    if isinstance(span, dict):
        if release not in span:
            raise ValueError(f"{unit['name']}: missing span entry for {release}")
        return span[release]
    return span


def compiler_profile(unit, release):
    """Limit compiler changes to explicitly identified release objects."""
    profiles = unit.get("compiler_profiles", {})
    if (not isinstance(profiles, dict)
            or (profiles and not unit.get("per_release"))
            or not set(profiles) <= set(unit_releases(unit))
            or any(v != "10.0b-fpd" for v in profiles.values())):
        raise ValueError(f"{unit['name']}: invalid compiler profile")
    if release in profiles:
        return "wcc100b", "/fpd"
    return "wcc386", ""


def checked_wcc100b(manifest):
    """The division compiler is needed only for members built with /fpd."""
    path = ROOT / "work" / "toolchain" / "wcc100b.exe"
    if not path.is_file():
        raise FileNotFoundError(f"Provide Watcom C32 10.0b WCC386.EXE as {path}")
    if digest(path) != manifest["wcc100b_sha256"]:
        raise ValueError("SHA-256 mismatch for Watcom C32 10.0b")
    return path


def compile_targets_for_unit(unit):
    releases = unit_releases(unit)
    if unit.get("per_release"):
        return [
            (release, f"{unit['name'][:6]}_{tag[0]}", f"/d{macro}")
            for release, (tag, macro) in RELEASE_DEFINES.items() if release in releases
        ]
    return [(None, unit["name"][:8], "")]


def header_digests(source_dir):
    return {
        p.name: digest(p)
        for p in sorted(source_dir.glob("*.h"))
    }


def published_headers(units):
    """Check the exact published C header before staging or reusing objects."""
    result = {}
    for unit in units:
        for name in unit.get("published_headers", ()):
            if name != "_rt_rand.h":
                raise ValueError(f"Unknown published header {name!r}")
            path = audio_random_data.SOURCES / name
            if digest(path) != audio_random_data.SOURCE_PINS[name]:
                raise ValueError(f"Altered published header {name}")
            result[name] = path
    return result


def unit_cache_key(unit, compiler_pin, extra_define="", *, source_dir=None, headers=None):
    source_dir = source_dir or C_SRC
    src_path = source_dir / unit["source"]
    state = {
        "unit": unit,
        "extra_define": extra_define,
        "source_sha256": digest(src_path),
        "headers": header_digests(source_dir) if headers is None else headers,
        "compiler": compiler_pin,
    }
    return sha256(json.dumps(state, sort_keys=True).encode("utf-8")).hexdigest()


@contextmanager
def compiler_slot():
    """Serialize staging, running and reading output within this checkout."""
    lock = ROOT / "work" / "c-compiler.lock"
    lock.parent.mkdir(exist_ok=True)
    with lock.open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise RuntimeError("Another PowerSlave compiler batch is active") from error
        yield


def run_dosbox_batch(dosbox, build_dir):
    """Run inside compiler_slot. subprocess.run kills and reaps its child on timeout."""
    conf = (
        "[sdl]\nfullscreen=false\noutput=surface\n"
        "[dosbox]\nmemsize=31\n"
        "[cpu]\ncore=dynamic\ncycles=max\n"
        "[mixer]\nnosound=true\n"
        "[midi]\nmididevice=none\n"
        f"[autoexec]\nmount c \"{build_dir}\"\nc:\ncall compile.bat\nexit\n"
    )
    (build_dir / "dosbox.conf").write_text(conf, encoding="ascii")
    done = build_dir / "done.txt"
    done.unlink(missing_ok=True)
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    result = subprocess.run(
        [str(dosbox), "-conf", str(build_dir / "dosbox.conf"), "-noconsole"],
        cwd=build_dir, env=env, capture_output=True, timeout=240,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode or not done.is_file() or done.read_text().strip() != "PASS":
        active = build_dir / "active.txt"
        stem = active.read_text().strip() if active.is_file() else ""
        detail = (result.stdout + result.stderr).decode(errors="replace")
        if re.fullmatch(r"[\w-]{1,8}", stem) and (build_dir / f"{stem}.log").is_file():
            detail = (build_dir / f"{stem}.log").read_text(errors="replace")
        raise RuntimeError(f"Staging failed (rc={result.returncode}) in {stem}: {detail[-900:]}")


def compile_units(units, build_dir, watcom_dir, dosbox_path, manifest, *, clean=False, source_dir=None):
    build_dir = Path(build_dir).resolve()
    if build_dir.parent != (ROOT / "work").resolve() or not re.fullmatch(r"[\w-]+", build_dir.name):
        raise ValueError("C build directory must be a named directory directly under work/")
    with compiler_slot():
        return _compile_units(units, build_dir, watcom_dir, dosbox_path, manifest, clean, source_dir or C_SRC)


def _compile_units(units, build_dir, watcom_dir, dosbox_path, manifest, clean, source_dir):
    wcc, w32, dosbox = verify_toolchain(watcom_dir, dosbox_path, manifest)
    headers = Path(watcom_dir) / "H"
    pin = dict(manifest["compiler"], headers={h: digest(headers / h) for h in SYSTEM_HEADERS})
    if pin["headers"]["malloc.h"] != c_inline.MALLOC_HEADER_SHA256:
        raise ValueError("Unexpected Watcom malloc.h")
    units = list(units)
    project = header_digests(source_dir)
    published = published_headers(units)
    for name in published:
        if (source_dir / name).exists():
            raise ValueError(f"Project header shadows published header {name}")
    if clean and build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)

    prov_path = build_dir / "c-provenance.json"
    prov = json.loads(prov_path.read_text(encoding="utf-8")) if prov_path.is_file() else {}
    dirty = []
    stems = set()
    obj_map = {}
    wcc100b = None
    for unit in units:
        for release, obj_stem, extra_define in compile_targets_for_unit(unit):
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,8}", obj_stem) or obj_stem.lower() in stems:
                raise ValueError(f"Invalid or duplicate DOS object name {obj_stem!r}")
            stems.add(obj_stem.lower())
            inputs = {name: audio_random_data.SOURCE_PINS[name] for name in unit.get("published_headers", ())}
            compiler, extra_flags = compiler_profile(unit, release)
            selected = pin
            if compiler == "wcc100b":
                if wcc100b is None:
                    wcc100b = checked_wcc100b(manifest)
                selected = dict(pin, name="Watcom C32 10.0b", wcc386_sha256=manifest["wcc100b_sha256"])
            options = " ".join(x for x in (extra_flags, extra_define) if x)
            key = unit_cache_key(unit, selected, options, source_dir=source_dir, headers=project | inputs)
            obj = build_dir / f"{obj_stem}.obj"
            obj_map[(unit["name"], release)] = obj
            if not obj.is_file() or prov.get(obj_stem) != [key, digest(obj)]:
                dirty.append((unit, obj_stem, options, key, compiler))

    if dirty:
        shutil.copy2(wcc, build_dir / "wcc386.exe")
        if wcc100b is not None:
            staged = build_dir / "wcc100b.exe"
            shutil.copy2(wcc100b, staged)
            if digest(staged) != manifest["wcc100b_sha256"]:
                raise ValueError("Watcom C32 10.0b changed during staging")
        shutil.copy2(w32, build_dir / "w32run.exe")
        h_dst = build_dir / "H"
        h_dst.mkdir(exist_ok=True)
        for header in SYSTEM_HEADERS:
            shutil.copy2(headers / header, h_dst / header)
        for name, path in published.items():
            shutil.copy2(path, h_dst / name)
            if digest(h_dst / name) != audio_random_data.SOURCE_PINS[name]:
                raise ValueError(f"Published header changed during staging: {name}")

        cmds = ["@echo off", "SET INCLUDE=C:\\H"]
        for header in sorted(source_dir.glob("*.h")):
            shutil.copy2(header, build_dir / header.name)
        for unit, obj_stem, options, _, compiler in dirty:
            src_file = source_dir / unit["source"]
            shutil.copy2(src_file, build_dir / unit["source"])
            flags = f"{unit['flags']} {options}".strip()
            for ext in ("obj", "log", "err"):
                (build_dir / f"{obj_stem}.{ext}").unlink(missing_ok=True)
            cmds.extend([
                f"echo {obj_stem}>active.txt",
                f"{compiler} {unit['source']} {flags} /fo={obj_stem}.obj > {obj_stem}.log",
                "if errorlevel 1 goto failed",
                f"if not exist {obj_stem}.obj goto failed",
            ])
        cmds.extend(["echo PASS>done.txt", "goto done", ":failed", "echo FAIL>done.txt", ":done"])
        (build_dir / "compile.bat").write_text("\r\n".join(cmds) + "\r\n", encoding="ascii", newline="")
        run_dosbox_batch(dosbox, build_dir)
        for unit, obj_stem, _, key, compiler in dirty:
            obj = build_dir / f"{obj_stem}.obj"
            log = (build_dir / f"{obj_stem}.log").read_text(errors="replace")
            if compiler == "wcc100b" and "Compiler  Version 10.0b" not in log:
                raise RuntimeError(f"Wrong Watcom compiler for {obj_stem}")
            if not obj.stat().st_size or not re.search(r"\b0 errors\b", log):
                raise RuntimeError(f"{compiler} failed for {unit['source']} ({obj_stem}):\n{log}")
            prov[obj_stem] = [key, digest(obj)]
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


def loader_context(release):
    """Read both copies of crossing fixups from independently pinned LE metadata."""
    layout = restored_layout(release)
    layout.loader(bytes(STUB_SIZE))  # Checks the ordered loader fingerprint.
    records = []
    for page, rows in enumerate(layout.image.fixup_pages):
        for kind, flags, displacement, obj in rows:
            site = page * PAGE + displacement
            records.append((site, kind, flags, obj, layout.operands[site][1], page))
    return {"loader": sorted(records), "data_start": layout.image.object_offset(3)}


def loader_records(release):
    return loader_context(release)["loader"]


def module_records(records, offset, size):
    first = bisect_left(records, offset, key=lambda row: row[0])
    end = bisect_left(records, offset + size, key=lambda row: row[0])
    return [[site - offset, *fields] for site, *fields in records[first:end]]


def code_span(unit, release, release_spans):
    """Use the same source, bindings and digest for single and batch checks."""
    name = resolve_span_name(unit, release)
    if isinstance(release_spans.get(name), list):
        offset, size, digest = release_spans[name]
        return dict(source=name, offset=offset, size=size, sha256=digest, bindings={})
    row = next(s for s in release_spans["extra_sources"] if s["source"] == name)
    return row if "bindings" in row else dict(row, bindings={})


def assemble_references(units, release, release_spans, nasm, scratch, jobs):
    """Whole modules use the digest directly. Assemble each other module once."""
    selected = {}
    for unit in units:
        if resolve_functions_for_release(unit, release) is not None:
            row = code_span(unit, release, release_spans)
            selected[row["source"]] = row
    return {row["source"]: body for row, body in assemble_spans(nasm, scratch, selected.values(), jobs)}


def _resolve_span_and_tables(unit, release, target_info, release_spans, debug, secs, code_idx, pubs):
    span_row = code_span(unit, release, release_spans)
    span_name = span_row["source"]
    offset = span_row["offset"]
    expected_size = span_row["size"]
    expected_sha = span_row["sha256"]
    bindings = span_row["bindings"]
    expected_relocs = span_row.get("relocations")

    loader = target_info.get("loader")
    descriptors = None
    if loader is not None:
        rows = module_records(loader, offset, expected_size)
        if expected_relocs is not None and rows != expected_relocs:
            raise ValueError(f"{span_name}: LE relocation descriptors differ")
        expected_relocs = rows
        descriptors = {site: (kind, flags, obj, target) for site, kind, flags, obj, target, _ in rows}

    symbol_map = unit.get("symbol_map", {})
    debug_globals = {}
    for address, selector, _, _, name in debug.globals:
        debug_globals.setdefault(name.decode("ascii"), set()).add((selector, address))

    return {
        "span_name": span_name,
        "span_row": None if isinstance(release_spans.get(span_name), list) else span_row,
        "offset": offset,
        "expected_size": expected_size,
        "expected_sha": expected_sha,
        "bindings": bindings,
        "expected_relocs": expected_relocs,
        "descriptors": descriptors,
        "symbol_map": symbol_map,
        "debug": debug,
        "debug_globals": debug_globals,
        "pub_map": {name: off for sec, off, name in pubs if sec == code_idx},
    }


def storage_records(release, loader, start=None):
    """Report LE sites and pages relative to DGROUP, as in the field catalog."""
    if loader is None:
        return None
    if start is None:
        start = restored_layout(release).image.object_offset(3)

    def records(base, size):
        return [[off, kind, flags, obj, target, page - start // PAGE]
                for off, kind, flags, obj, target, page in module_records(loader, start + base, size)]

    return records


def local_targets(debug, owner, sections, code_idx, definitions, externals, indices, demand):
    """Resolve OMF local indices only against this object's own static definitions."""
    targets = {}
    for segment, off, name in definitions:
        if (not 0 < segment < len(sections) or not sections[segment]
                or not 0 <= off < len(sections[segment]["data"]) or name in targets):
            raise ValueError(f"Invalid local definition {name}")
        # Watcom global types 5 and 3 denote module-local code and data.
        selector, kind = (1, 5) if segment == code_idx else (3, 3)
        key = owner, selector, kind, name.encode("ascii")
        found = [addr for addr, obj, module, flags, symbol in debug.globals
                 if (module, obj, flags, symbol) == key]
        if selector == 3 and name in demand:
            if found and found != [demand[name]]:
                raise ValueError(f"Conflicting private storage for {name}")
            found = [demand[name]]
        if len(found) != 1:
            raise ValueError(f"Missing or ambiguous module-local symbol {name}")
        targets[name] = selector, found[0]
    resolved = {}
    for index, name in enumerate(externals):
        if index in indices:
            if name not in targets:
                raise ValueError(f"Missing LPUBDEF for {name}")
            resolved[index] = targets[name]
        elif name in targets:
            raise ValueError(f"Global reference to private definition {name}")
    return resolved


def _verify_literal_order(unit, release, tables, secs, code_idx, fixups):
    """Authenticate the selected module strings before checking each LE target."""
    if tables["descriptors"] is None or "verified_bases" in tables:
        raise ValueError("Ordered literals require independent LE records and one storage mode")
    offset, size = tables["offset"], tables["expected_size"]
    entries = code_entries(tables["debug"], offset, size)
    selected = resolve_functions_for_release(unit, release)
    ranges = [(start, _next_boundary(entries, start, size)) for start, name in entries
              if selected is None or name in selected]
    targets = [value for site, (_, _, obj, value) in tables["descriptors"].items()
               if obj == 3 and any(lo <= site < hi for lo, hi in ranges)]
    index, = [i for i, s in enumerate(secs) if s and s["name"] == "CONST" and s["cls"] == "DATA"]
    uses = []
    for f in fixups:
        if f.segment == index:
            raise ValueError("Fixup in ordered literal storage")
        if f.target == (0, index):
            if f.segment != code_idx or f.relative or f.location != 9 or f.width != 4:
                raise ValueError("Expected a 32-bit CODE reference to ordered literals")
            uses.append(unpack_from("<i", secs[code_idx]["data"], f.offset)[0] + f.displacement)
    return {index: ordered_literals(release, tables["debug"], offset, size,
                                    secs[index]["data"], targets, uses)}


def _object_tables(blob, unit, release, target_info, release_spans, debug):
    local_publics = []
    secs, pubs = read_object(blob, local_publics=local_publics)
    code_idx = next(i for i, s in enumerate(secs) if s and s["cls"] == "CODE")
    pubs += local_publics
    tables = _resolve_span_and_tables(unit, release, target_info, release_spans, debug, secs, code_idx, pubs)
    indices = set()
    externals = read_externals(blob, local_indices=indices)
    if unit.get("verify_aligned_strings") and not unit.get("verify_storage"):
        raise ValueError("Aligned strings require full storage verification")
    if unit.get("verify_storage") or unit.get("verify_initializers"):
        fixups = read_fixups(blob)
        named = data_targets(debug, tables["offset"], secs, pubs, local_publics,
                             externals, indices, fixups)
        callbacks = None
        if resolve_functions_for_release(unit, release) is None:
            other = [f for f in fixups if f.target[0] != 2 or f.target[1] not in named]
            callbacks = callback_targets(debug, tables["offset"], len(secs[code_idx]["data"]),
                                         code_idx, pubs, local_publics, externals, indices, other)
        tables["verified_bases"] = verify_storage(
            debug, release_spans, tables["offset"], secs, pubs, fixups, callbacks=callbacks, data_targets=named,
            records=storage_records(release, target_info.get("loader"), target_info.get("data_start")),
            initialized_only=not unit.get("verify_storage"),
            string_release=release if unit.get("verify_aligned_strings") else None,
            include_private=True, keyboard=unit.get("name") == "keyboard",
            random_release=release if unit.get("verify_random_tail") else None,
        )
    if unit.get("verify_const2"):
        if "verified_bases" in tables:
            raise ValueError("Use one storage verification mode")
        tables["verified_bases"] = verify_table(
            debug, release_spans, tables["offset"], secs, read_fixups(blob),
            storage_records(release, target_info.get("loader"), target_info.get("data_start")),
        )
    if unit.get("verify_literal_order"):
        tables["ordered_literals"] = _verify_literal_order(
            unit, release, tables, secs, code_idx, read_fixups(blob),
        )
    demand = {}
    if "/d2" in unit.get("flags", "").split():
        demand = hmi_debug.verify_object(
            release, debug, tables["offset"], tables["expected_size"],
            blob, secs, code_idx, local_publics,
        )
    tables["externals"] = externals
    tables["locals"] = {}
    if indices or local_publics:
        owner = module_at(debug, 1, tables["offset"], 1)
        tables["locals"] = local_targets(
            debug, owner, secs, code_idx, local_publics, externals, indices, demand,
        )
    return secs, pubs, code_idx, tables


def _apply_code_fixup(code, fixup, code_idx, secs, offset, tables, exts, unit_name, release,
                      reloc_sites, *, slice_shift=0, reloc_offset=None, got_pub_to_ref=None):
    """Apply a single OMF CODE fixup; slice_shift maps .obj offset -> reference offset."""
    if fixup.location != 9 or fixup.width != 4:
        raise ValueError(f"{unit_name}: expected a 32-bit OMF offset at {fixup.offset:#x}")
    method, idx = fixup.target
    addend = unpack_from("<i", code, fixup.offset)[0] + fixup.displacement
    site = fixup.offset if reloc_offset is None else reloc_offset
    pc = offset + site + 4

    def absolute(value, obj):
        if fixup.relative or site in reloc_sites:
            raise ValueError(f"{unit_name}: invalid or repeated absolute fixup at {site:#x}")
        # With an explicit segment frame WLINK uses that segment's LE
        # object even when the offset resolves to a different external.
        # A USE32 declaration in the wrong segment can pass a byte check.
        if fixup.frame[0] == 0:
            index = fixup.frame[1]
            section = secs[index] if 0 < index < len(secs) else None
            selector = {"CODE": 1, "DATA": 3, "BSS": 3}.get(section["cls"]) if section else None
            if selector != obj:
                raise ValueError(f"{unit_name}: incompatible OMF segment frame at {site:#x}")
        value &= 0xFFFFFFFF
        descriptors = tables["descriptors"]
        if descriptors is not None:
            expected = (7, 16 if value > 0xFFFF else 0, obj, value)
            if descriptors.get(site) != expected:
                raise ValueError(f"{unit_name} ({release}): LE target mismatch at {site:#x}, "
                                 f"OMF {expected} vs LE {descriptors.get(site)}")
        pack_into("<I", code, fixup.offset, value)
        reloc_sites.add(site)

    if method == 0 and idx == code_idx:
        if fixup.relative:
            target_off = got_pub_to_ref[addend] if got_pub_to_ref and addend in got_pub_to_ref else (addend + slice_shift)
            pack_into("<i", code, fixup.offset, (offset + target_off) - pc)
        else:
            absolute(offset + addend + slice_shift, 1)
        return
    if method == 0 and secs[idx] and secs[idx]["name"] in ("_DATA", "_BSS"):
        base = tables.get("verified_bases", {}).get(idx)
        if base is None or tables["descriptors"] is None or not 0 <= addend < len(secs[idx]["data"]):
            raise ValueError(f"{unit_name}: unverified or out-of-range private storage")
        absolute(base + addend, 3)
        return
    if method == 0 and secs[idx] and secs[idx]["cls"] == "DATA":
        if idx in tables.get("ordered_literals", {}):
            target = tables["ordered_literals"][idx].get(addend)
            if target is None:
                raise ValueError(f"{unit_name}: invalid ordered literal start")
        else:
            target = resolve_literal(release, tables["debug"], offset + site, secs[idx], addend,
                                     verified_base=tables.get("verified_bases", {}).get(idx))
        absolute(target, 3)
        return
    if method != 2:
        raise ValueError(f"{unit_name}: unsupported OMF target method {method} at {fixup.offset:#x}")
    if idx in tables["locals"]:
        selector, address = tables["locals"][idx]
        if fixup.relative:
            if selector != 1:
                raise ValueError(f"{unit_name}: relative fixup to local data")
            pack_into("<i", code, fixup.offset, address + addend - pc)
        else:
            absolute(address + addend, selector)
        return
    raw_sym = exts[idx]
    sym = tables["symbol_map"].get(raw_sym, raw_sym)
    if sym in tables["pub_map"]:
        target = offset + tables["pub_map"][sym] + addend
        if fixup.relative:
            pack_into("<i", code, fixup.offset, target - pc)
        else:
            absolute(target, 1)
    elif sym in tables["bindings"]:
        val = tables["bindings"][sym]
        if fixup.relative:
            pack_into("<i", code, fixup.offset, val + addend - pc)
        else:
            # Unnamed module storage is in DGROUP. Named globals can also
            # denote CODE, so retain the selector where debug records supply it.
            selectors = {sel for sel, addr in tables["debug_globals"].get(sym, ()) if addr == val}
            if len(selectors) > 1:
                raise ValueError(f"{unit_name}: ambiguous object for {sym}")
            absolute(val + addend, next(iter(selectors), 3))
    elif sym in tables["debug_globals"] and len(tables["debug_globals"][sym]) == 1:
        sel, addr = next(iter(tables["debug_globals"][sym]))
        if fixup.relative:
            if sel != 1:
                raise ValueError(f"{unit_name}: relative fixup crosses object for {sym}")
            pack_into("<i", code, fixup.offset, addr + addend - pc)
        else:
            absolute(addr + addend, sel)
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


def code_entries(debug, offset, size):
    """Preserve all public names, including aliases at the same entry point."""
    return sorted(
        (addr - offset, name.decode("ascii"))
        for addr, selector, _, _, name in debug.globals
        if selector == 1 and offset <= addr < offset + size
    )


def _following_dispatch_start(tables, code, publics, start, end, returns=(), *, require_bound=False):
    """Separate a leading switch table from a local or proven common return."""
    span = tables["span_row"]
    desc = tables["descriptors"]
    if span is None or desc is None or end == len(code):
        return end
    tails = [r for r in span.get("data_ranges", ()) if r["kind"] == "dispatch_targets"
             and r["offset"] + r["size"] == end]
    if len(tails) != 1:
        return end
    ranges = module_data_ranges(span, code)
    table = tails[0]["offset"]
    # WCC aligns within the contribution. Its final LE address can be unaligned.
    before = next((r for r in ranges if r["offset"] + r["size"] == table), None)
    values = before["offset"] if before and before["kind"] == "switch_values" else None
    lead = table if values is None else values
    if lead % 4 or table + 8 > end:
        return end
    if values is not None:
        before = next((r for r in ranges if r["offset"] + r["size"] == lead), None)
    stop = lead
    if before and before["kind"] == "alignment":
        stop = before["offset"]
        if lead - stop != -stop % 4:
            return end
    if stop <= start:
        return end
    # Only a final JMP proved by exact assembly in both procedure orders
    # may replace the local RET. Never infer an exit from a raw E9 byte.
    shared = any(start + at + 5 == stop and len(raw) == 5 and raw[0] == code[stop - 5] == 0xe9
                 for at, raw in returns)
    if not shared and code[stop - 1] != 0xc3:
        # Watcom also uses RET imm16 when the callee pops stack arguments.
        # Require complete DWORD slots and keep all three bytes in the exact
        # function comparison. Neither data nor a fixup may supply the RET.
        ret = stop - 3
        if ret < start or code[ret] != 0xc2:
            return end
        cleanup = unpack_from("<H", code, ret + 1)[0]
        if not cleanup or cleanup % 4:
            return end
        if any(ret < site + 4 and site < stop for site in desc):
            return end
        if any(r["offset"] < stop and ret < r["offset"] + r["size"] for r in ranges):
            return end

    base = span["offset"]
    limit = _next_boundary(publics, end, len(code))

    def code_pointer(site):
        target = unpack_from("<I", code, site)[0]
        if desc.get(site) != (7, 16 if target > 0xffff else 0, 1, target):
            raise ValueError("Dispatch pointer differs from LE code relocation")
        return target - base

    for site in range(table, end, 4):
        dest = code_pointer(site)
        if not end <= dest < limit or any(r["offset"] <= dest < r["offset"] + r["size"] for r in ranges):
            return end
    if values is not None:
        # ProcessSpriteTag scans descending words with REPNE SCASW.
        # ECX starts one above the case count. A miss scans the low
        # word of the default pointer and leaves ECX zero either way.
        if (span.get("source") not in ("init.s", "init_eu.s", "init_early.s")
                or (start, "InitSectFlag_") not in publics or (end, "ProcessSpriteTag_") not in publics):
            return end
        users = sorted(site for site, (_, _, obj, target) in desc.items()
                       if obj == 1 and stop <= target - base < end)
        if len(users) != 2 or users[1] - users[0] != 14:
            return end
        scan, jump = users
        lo = scan - 20
        if (lo < end or jump + 4 > limit or code_pointer(scan) != values
                or code_pointer(jump) != table or code[stop - 1] != 0xc3):
            return end
        if any(r["offset"] < jump + 4 and r["offset"] + r["size"] > lo for r in ranges):
            return end
        if any(p not in users and lo < p + 4 and p < jump + 4 for p in desc):
            return end
        count = (table - values) // 2 + 1
        default = scan - 6 + unpack_from("<i", code, scan - 10)[0]
        if (count != (38 if span["source"] == "init_early.s" else 40)
                or end - table != 4 * count or default != code_pointer(table)
                or any(code_pointer(s) < jump + 4 for s in range(table, end, 4))
                or default < jump + 4 or unpack_from("<H", code, values)[0] != 938
                or code[lo:scan - 10] != bytes.fromhex("8d 42 c3 3d aa 03 00 00 0f 87")
                or code[scan - 6] != 0xb9 or unpack_from("<I", code, scan - 5)[0] != count
                or code[scan - 1] != 0xbf
                or code[scan + 4:jump] != bytes.fromhex("f2 66 af 6b c6 2b 2e ff 24 8d")):
            return end
        return stop

    users = [site for site, (_, _, obj, target) in desc.items()
             if obj == 1 and table <= target - base < end]
    if not 1 <= len(users) <= 2:
        return end
    first = min(users)
    if not end + 4 <= first <= limit - 4 or code_pointer(first) != table:
        return end
    if any(r["offset"] < first + 4 and r["offset"] + r["size"] > first - 4 for r in ranges):
        return end
    # A scaled SIB index, or a separately scaled EDX with a checked spill.
    scaled = (code[first - 4:first - 1] == b"\x2e\xff\x24"
              and code[first - 1] & 0xc7 == 0x85 and code[first - 1] != 0xa5)
    spilled = code[first - 3:first] == b"\x2e\xff\xa2" and len(users) == 1
    if not scaled and not spilled:
        return end

    # A contiguous pointer run may contain two switches. A recognized
    # bound limits the first one, even if the other relocation is missing.
    def switch_size(site, lower):
        if (site - 13 >= lower and code[site - 13:site - 11] == b"\x83\xf8"
                and code[site - 4:site] == b"\x2e\xff\x24\x85"):
            # CMP EAX,imm8 / JA / JMP CS:[EAX*4+disp32]
            lo, branch = site - 13, site - 10
            bound = unpack_from("<b", code, lo + 2)[0]
        elif (site - 19 >= lower and code[site - 19:site - 17] == b"\x66\x3d"
              and code[site - 9:site] == b"\x25\xff\xff\0\0\x2e\xff\x24\x85"):
            # CMP AX,imm16 / JA / AND EAX,0xffff / JMP CS:[EAX*4+disp32]
            lo, branch = site - 19, site - 15
            bound = unpack_from("<H", code, lo + 2)[0]
        elif (site - 21 >= lower and code[site - 21:site - 18] == b"\x66\x83\xff"
              and code[site - 11:site] == b"\x31\xc0\x66\x89\xf8\xc1\xe0\x02\x2e\xff\xa0"):
            # CMP DI,imm8 / JA / XOR EAX,EAX / MOV AX,DI / SHL EAX,2 / JMP CS:[EAX+disp32]
            lo, branch = site - 21, site - 17
            bound = unpack_from("<b", code, lo + 3)[0]
        elif (site - 40 >= lower and code[site - 4:site] == b"\x2e\xff\x24\x95"
              and code[site - 20:site - 5] == b"\x89\xf5\xc1\xe5\x03\x01\xf5\xc1\xe5\x02\x01\xf5\x89\x44\x24"):
            # ProcessSectorTag checks AX, zero extends it into EDX and
            # computes speed and sector offsets without changing EDX.
            if code[site - 30:site - 20] == b"\x31\xd2\x66\x89\xc2\x6b\x44\x24\x54\x64":
                lo, slot = site - 40, 0x58
            elif (site - 42 >= lower and code[site - 32:site - 20]
                  == b"\x31\xd2\x8b\x5c\x24\x54\x66\x89\xc2\x6b\xc3\x64"):
                lo, slot = site - 42, 0x4c
            else:
                return 0
            if code[lo:lo + 2] != b"\x66\x3d" or code[site - 5] != slot:
                return 0
            branch = lo + 4
            bound = unpack_from("<H", code, lo + 2)[0]
        elif site - 19 >= lower and (
                code[site - 19:site - 16] in (b"\x66\x83\xfe", b"\x66\x83\xff")
                or code[site - 9:site - 4] in (b"\x31\xc0\x66\x89\xf0", b"\x31\xc0\x66\x89\xf8")):
            # The queen head and egg switches clear EAX and copy the
            # checked index from SI or DI into AX before the scaled jump.
            lo, branch = site - 19, site - 15
            ops = code[lo:site]
            if (ops[:3], ops[10:]) not in (
                (b"\x66\x83\xfe", b"\x31\xc0\x66\x89\xf0\x2e\xff\x24\x85"),
                (b"\x66\x83\xff", b"\x31\xc0\x66\x89\xf8\x2e\xff\x24\x85"),
            ):
                return 0
            bound = unpack_from("<b", ops, 3)[0]
        elif site - 23 >= lower and (
                code[site - 23:site - 19] == b"\x66\x83\x7c\x24"
                or code[site - 11:site - 5] == b"\x31\xc0\x66\x8b\x44\x24"):
            # FuncWasp compares the action on the stack and reloads that
            # same word into zero-extended EAX for the scaled jump.
            lo, branch = site - 23, site - 17
            ops = code[lo:site]
            if (ops[:4] != b"\x66\x83\x7c\x24" or ops[4] != ops[18]
                    or ops[12:18] != b"\x31\xc0\x66\x8b\x44\x24"
                    or ops[19:] != b"\x2e\xff\x24\x85"):
                return 0
            bound = unpack_from("<b", ops, 5)[0]
        elif site - 28 >= lower and (
                code[site - 28:site - 25] == b"\x66\x83\xfb"
                or code[site - 18:site - 10] == b"\x31\xc0\x66\x89\xd8\x8b\x5c\x24"):
            # FuncSet copies the checked BX into EAX before reusing EBX
            # for the frame flag. The flag must leave the index intact.
            lo, branch = site - 28, site - 24
            ops = code[lo:site]
            if (ops[:3] != b"\x66\x83\xfb"
                    or ops[10:18] != b"\x31\xc0\x66\x89\xd8\x8b\x5c\x24"
                    or ops[19:] != b"\x30\xff\x80\xe3\x80\x2e\xff\x24\x85"):
                return 0
            bound = unpack_from("<b", ops, 3)[0]
        elif spilled:
            # WCC saves EDX, checks DX, then reloads it zero-extended. It
            # spills the scaled index while testing a separate frame flag.
            lo = site - 48
            if lo < lower:
                return 0
            ops = code[lo:site]
            if (ops[:3] != b"\x89\x54\x24" or ops[4:7] != b"\x66\x83\xfa"
                    or ops[14:20] != b"\x31\xd2\x66\x8b\x54\x24"
                    or ops[21:27] != b"\xc1\xe2\x02\x89\x54\x24"
                    or ops[28:31] != b"\x8b\x54\x24"
                    or ops[32:40] != b"\x30\xf6\x80\xe2\x80\x89\x54\x24"
                    or ops[41:44] != b"\x8b\x54\x24"):
                return 0
            # Both reloads must use their original slots. The frame flag
            # must never overwrite the index used by JMP CS:[EDX+disp32].
            slots = {ops[3], ops[27], ops[31], ops[40]}
            if (ops[3] != ops[20] or ops[27] != ops[44] or len(slots) != 4
                    or any(slot >= 128 or slot % 4 for slot in slots)):
                return 0
            branch = lo + 8
            bound = unpack_from("<b", ops, 7)[0]
        else:
            return None
        if bound < 1 or code[branch:branch + 2] != b"\x0f\x87":
            return 0
        if any(r["offset"] < site + 4 and r["offset"] + r["size"] > lo for r in ranges):
            return 0
        if any(p != site and lo < p + 4 and p < site + 4 for p in desc):
            return 0
        # JA rel32 must reach code in the same following public.
        default = branch + 6 + unpack_from("<i", code, branch + 2)[0]
        if not site + 4 <= default < limit or any(
                r["offset"] <= default < r["offset"] + r["size"] for r in ranges):
            return 0
        return 4 * (bound + 1)

    size = switch_size(first, end)
    if size is None:
        # Moving an omitted table between assembly orders needs a proved
        # bound even if the preceding public has its own RET.
        return stop if not (shared or require_bound) and len(users) == 1 else end
    split = table + size
    if len(users) == 1:
        return stop if split == end else end
    second = max(users)
    if not size or second + 4 > limit or code_pointer(second) != split:
        return end
    tail = switch_size(second, first + 4)
    return stop if tail and split + tail == end else end


def link_code_functions(obj_bytes, unit, release, target_info, release_spans, debug,
                        selected_fns, *, scratch=None, nasm=None, matched_ranges=None):
    """Link and verify a subset of functions in a unit against the assembled reference."""
    secs, pubs, code_idx, tables = _object_tables(obj_bytes, unit, release, target_info, release_spans, debug)
    code = bytearray(secs[code_idx]["data"])
    exts = tables["externals"]

    offset = tables["offset"]
    expected_size = tables["expected_size"]
    ref_pubs = code_entries(debug, offset, expected_size)
    ref_pub_map = {name: off for off, name in ref_pubs}
    tables["pub_map"] = ref_pub_map
    got_pubs = sorted((off, name) for sec, off, name in pubs if sec == code_idx)
    got_pub_map = {name: off for off, name in got_pubs}
    got_pub_to_ref = {off: ref_pub_map[name] for off, name in got_pubs if name in ref_pub_map}

    if "references" in target_info:
        ref_code = target_info["references"][tables["span_name"]]
    else:
        if nasm is None:
            nasm = select_nasm()
        if scratch is None:
            with tempfile.TemporaryDirectory() as tmp_dir:
                ref_code = assemble(nasm, Path(tmp_dir), tables["span_name"], **tables["bindings"])
        else:
            ref_code = assemble(nasm, scratch, tables["span_name"], **tables["bindings"])
    if len(ref_code) != expected_size or sha256(ref_code).hexdigest() != tables["expected_sha"]:
        raise ValueError(f"{tables['span_name']}: assembled reference size or SHA-256 mismatch")

    fixups = [f for f in read_fixups(obj_bytes) if f.segment == code_idx]
    returns = {}
    if "shared_returns" in unit:
        def dispatch_end(start, end, transfers):
            return _following_dispatch_start(tables, ref_code, ref_pubs, start, end, transfers,
                                             require_bound=True)

        returns = c_shared_returns.verify(
            ROOT / "src" / tables["span_name"], tables["bindings"], ref_code,
            ref_pubs, code, got_pubs, fixups, selected_fns, unit["shared_returns"],
            dispatch_end=dispatch_end,
        )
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
            if fixup.offset < got_end and fixup.offset + fixup.width > got_start:
                if not (got_start <= fixup.offset and fixup.offset + fixup.width <= got_end):
                    raise ValueError(f"{unit['name']}: OMF fixup crosses {fn} boundary")
                _apply_code_fixup(
                    code, fixup, code_idx, secs, offset, tables, exts, unit["name"], release,
                    reloc_sites, slice_shift=slice_shift, reloc_offset=fixup.offset - got_start + ref_start,
                    got_pub_to_ref=got_pub_to_ref,
                )

        got_slice = bytes(code[got_start:got_end])
        ref_slice = ref_code[ref_start:ref_end]
        if len(got_slice) < len(ref_slice):
            stop = _following_dispatch_start(tables, ref_code, ref_pubs, ref_start, ref_end,
                                             returns.get(fn, ()))
            if stop != ref_end and stop - ref_start == len(got_slice):
                ref_slice = ref_code[ref_start:stop]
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
        if not c_shared_returns.compare(got_slice, ref_slice, returns.get(fn, ())):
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
        if matched_ranges is not None:
            matched_ranges.append((offset + ref_start, len(got_slice)))
        matched.extend(got_slice)
    return bytes(matched), len(matched)


def link_code_section(obj_bytes, unit, release, target_info, release_spans, debug, *,
                      scratch=None, nasm=None, matched_ranges=None):
    selected_fns = resolve_functions_for_release(unit, release)
    if selected_fns is not None:
        return link_code_functions(
            obj_bytes, unit, release, target_info, release_spans, debug,
            selected_fns, scratch=scratch, nasm=nasm, matched_ranges=matched_ranges,
        )

    secs, pubs, code_idx, tables = _object_tables(obj_bytes, unit, release, target_info, release_spans, debug)
    code = bytearray(secs[code_idx]["data"])
    exts = tables["externals"]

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

    entries = sorted((off, name) for sec, off, name in pubs if sec == code_idx)
    if entries != code_entries(debug, offset, expected_size):
        raise ValueError(f"{unit['name']} ({release}): public CODE entries differ")

    # A complete compiler contribution may precede WLINK alignment. Check
    # the full span digest, but never append padding to the returned CODE
    # or award it credit. Only accept a declared, minimal zero-fill tail.
    digest = sha256(code)
    missing = expected_size - len(code)
    if missing:
        span = tables["span_row"]
        if not (span and 0 < missing < 16 and any(
            item["kind"] == "zero_alignment" and item["offset"] == len(code)
            and item["size"] == missing for item in module_data_ranges(span)
        )):
            raise ValueError(f"{unit['name']} ({release}): size {len(code)} != expected {expected_size}")
        digest.update(bytes(missing))
    actual_sha = digest.hexdigest()
    if actual_sha != expected_sha:
        raise ValueError(f"{unit['name']} ({release}): SHA-256 {actual_sha} != expected {expected_sha}")
    if expected_relocs is not None:
        exp_sites = {r[0] for r in expected_relocs}
        if reloc_sites != exp_sites:
            raise ValueError(f"{unit['name']} ({release}): relocation sites {sorted(reloc_sites)} != {sorted(exp_sites)}")
    if matched_ranges is not None:
        matched_ranges.append((offset, len(code)))
    return bytes(code), len(code)


def instruction_sites(ranges, spans):
    """Count overlapping entries once and exclude embedded tables and alignment."""
    sites = set()
    for offset, length in ranges:
        sites.update(range(offset, offset + length))
    for span in spans["extra_sources"]:
        if not any(span["offset"] <= start < span["offset"] + span["size"] for start, _ in ranges):
            continue
        for data in module_data_ranges(span):
            start = span["offset"] + data["offset"]
            sites.difference_update(range(start, start + data["size"]))
    return sites


def release_coverage_row(units, span_bytes, instructions, inline_c, total_code_bytes):
    if not 0 <= inline_c <= instructions <= span_bytes <= total_code_bytes:
        raise ValueError("Invalid span or inline count")
    native_c = instructions - inline_c
    remaining_asm = total_code_bytes - native_c
    return {
        "units": units,
        "span_bytes": span_bytes,
        "instruction_bytes": native_c,
        "c_bytes": native_c,
        "inline_asm_bytes": inline_c,
        "remaining_asm_bytes": remaining_asm,
        "code_object_bytes": total_code_bytes,
        "c_percent": 100.0 * native_c / total_code_bytes,
        "remaining_asm_percent": 100.0 * remaining_asm / total_code_bytes,
    }


def linked_units(units, obj_map, release, spans, nasm, scratch, jobs):
    """Check the same release bindings in focused probes and the complete C verifier."""
    units = [unit for unit in units if release in unit_releases(unit)]
    if not units:
        return
    target_info = {
        **loader_context(release),
        "references": assemble_references(units, release, spans, nasm, scratch, jobs),
    }
    debug = restored_debug(release)
    for unit in units:
        obj_path = obj_map.get((unit["name"], release)) or obj_map[(unit["name"], None)]
        blob = obj_path.read_bytes()
        ranges = []
        link_code_section(
            blob, unit, release, target_info, spans, debug,
            scratch=scratch, nasm=nasm, matched_ranges=ranges,
        )
        yield unit, obj_path, blob, ranges


def verify_c_restoration(build_dir=ROOT / "work" / "c-build", watcom_dir=DEFAULT_WATCOM,
                         dosbox_path=DEFAULT_DOSBOX, *, clean=False, jobs=min(8, os.cpu_count() or 1)):
    if jobs < 1:
        raise ValueError("Expected at least one assembler worker")
    manifest = load_manifest()
    units = manifest["units"]
    obj_map = compile_units(units, build_dir, watcom_dir, dosbox_path, manifest, clean=clean)
    spans = json.loads((INPUTS / "source-spans.json").read_text(encoding="utf-8"))
    proofs = json.loads(c_inline.CATALOG.read_text(encoding="ascii"))
    mixed = {}
    for unit in units:
        source = c_inline.expanded_source(C_SRC / unit["source"], watcom=watcom_dir)
        for release, stem, define in compile_targets_for_unit(unit):
            if has_inline_asm(source, define):
                mixed[stem] = source
    if mixed.keys() != proofs.keys():
        raise ValueError("Inline measurements do not cover the compiled units. Run tools/c_inline.py")
    summary = {}
    nasm = select_nasm()
    with tempfile.TemporaryDirectory() as tmp_dir:
        scratch = Path(tmp_dir)
        for release, *_ in TARGETS:
            matched_ranges = []
            checked = 0
            inline = set()
            for unit, obj_path, blob, ranges in linked_units(
                    units, obj_map, release, spans[release], nasm, scratch, jobs):
                checked += 1
                if obj_path.stem in mixed:
                    inline.update(c_inline.measured_sites(
                        mixed[obj_path.stem], blob, proofs[obj_path.stem],
                        resolve_functions_for_release(unit, release), ranges,
                    ))
                matched_ranges.extend(ranges)
            sites = instruction_sites(matched_ranges, spans[release])
            if not inline <= sites:
                raise ValueError(f"{release}: inline measurement includes data or alignment")
            total = spans[release]["code_object_size"]
            span_bytes = len({i for at, size in matched_ranges for i in range(at, at + size)})
            row = release_coverage_row(checked, span_bytes, len(sites), len(inline), total)
            summary[release] = row
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "work" / "c-build")
    parser.add_argument("--watcom", type=Path, default=DEFAULT_WATCOM)
    parser.add_argument("--dosbox", type=Path, default=DEFAULT_DOSBOX)
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 1),
                        help="Host assembler workers. DOSBox always runs serially.")
    args = parser.parse_args(argv)
    summary = verify_c_restoration(args.build, args.watcom, args.dosbox, clean=args.clean, jobs=args.jobs)
    for release, row in summary.items():
        print(
            f"{release}: {row['units']} C units, "
            f"{row['instruction_bytes']} C instruction bytes, "
            f"matched spans {row['span_bytes']}/{row['code_object_bytes']}, "
            f"{row['inline_asm_bytes']} inline assembly bytes MATCH"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
