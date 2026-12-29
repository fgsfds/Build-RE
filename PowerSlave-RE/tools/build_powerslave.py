"""Build and verify PowerSlave / Exhumed using three pinned reference images."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import os
import subprocess
import tempfile
import threading
import zlib

from angle_table import nasm_source
from fixed_tables import sine_nasm_source
from text2_data import nasm_source as text2_nasm_source
from plain_text_data import nasm_source as plain_text_nasm_source
from audio_random_data import nasm_source as audio_random_nasm_source
from keyboard_data import nasm_source as keyboard_nasm_source
from keyboard_names import nasm_source as keyboard_names_nasm_source
from keyboard_record_retention import nasm_source as keyboard_retention_nasm_source
from keyboard_header_retention import nasm_source as keyboard_header_nasm_source
from sdk_record_retention import nasm_source as sdk_retention_nasm_source
from script_record_retention import nasm_source as script_retention_nasm_source
from wad_record_retention import nasm_source as wad_retention_nasm_source
from xmidi_record_retention import nasm_source as xmidi_retention_nasm_source
from xmidi_tag_retention import nasm_source as xmidi_tag_nasm_source
from file_record_retention import nasm_source as file_retention_nasm_source
from player_gun_data import nasm_source as player_gun_nasm_source
from dos_stub_sources import LOAD_BASE, LOAD_SIZE, restored_le_padding, restored_mz_header, stub_source_bytes, stub_source_spans, verify_stub_code, verify_stub_relocations
from gnu_assembly import assemble_gnu, select_tools
from legacy_nasm import select_legacy_nasm
from le_metadata import restored_image, restored_layout
from runtime import link_clib, read_clib
from object_sources import object_source_spans, physical_object_span
from source_modules import covered_source_spans, verify_covered_subspans, verify_module_relocations
from watcom_debug import encode_debug
from watcom_metadata import restored_debug

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
INPUTS = TOOLS / "inputs"
STUB_SHA256 = "b852ae395b9ad04503fc907ad03fa28ea6a17bf5f6c2be045bf96f7177592699"
TARGETS = (
    ("powerslave-us-retail", "PS.EXE", 818966, 0xBEBF9963,
     "208a361e339369cc04a57e8c1a0358a688e797231a2be06fba7fb94d526ef718", 0x7070, 0x36B51),
    ("exhumed-eu-retail", "EX.EXE", 825341, 0x08B4E9A2,
     "83ed7fb7a440e5364409516c9ff1798e29e00aa438a9de0348e1277c73e6691a", 0x6FA8, 0x36C5F),
    ("powerslave-1996-09-24-modified", "PS.EXE", 812009, 0xD5E90245,
     "1d4cd21ac8b37f6208584ff01d455cf75295268d962f2e1872c1a00ebbee7ac2", 0x7278, 0x356EF),
)


def select_nasm(override=None):
    if override:
        candidate = Path(override)
        return str(candidate.resolve()) if candidate.is_file() else override
    if os.name != "nt":
        return "nasm"
    for line in (TOOLS / "inputs.sha256").read_text(encoding="ascii").splitlines():
        expected, relative = line.split("  ", maxsplit=1)
        if hashlib.sha256((INPUTS / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Bundled NASM input failed SHA-256 verification: {relative}")
    return str(INPUTS / "nasm" / "nasm.exe")


def assemble_spans(nasm, scratch, spans, jobs=min(8, os.cpu_count() or 1)):
    """Assemble every span in private worker scratch and consume it in input order."""
    if jobs < 1:
        raise ValueError("Expected at least one assembler worker")
    spans = list(spans)
    if jobs == 1:
        for span in spans:
            yield span, assemble(nasm, scratch, span["source"], **span["bindings"])
        return

    # Check the pinned GNU suite at the boundaries of this frozen batch.
    # The standalone and serial paths still verify it on each invocation.
    tools = select_tools() if any(x["source"].endswith(".s") for x in spans) else None
    local = threading.local()

    def assemble_one(span):
        if not hasattr(local, "directory"):
            local.directory = Path(tempfile.mkdtemp(prefix="assembler-", dir=scratch))
        name = span["source"]
        if name.endswith(".s"):
            return assemble_gnu(ROOT / "src" / name, local.directory, span["bindings"], tools=tools)
        return assemble(nasm, local.directory, name, **span["bindings"])

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        yield from zip(spans, pool.map(assemble_one, spans), strict=True)
    if tools is not None and select_tools() != tools:
        raise ValueError("GNU tool selection changed during assembly")


def assemble(nasm, scratch, filename, **bindings):
    if filename.endswith(".s"):
        return assemble_gnu(ROOT / "src" / filename, scratch, bindings)
    if filename.endswith(".legacy.asm"):
        nasm = select_legacy_nasm()
    dest = scratch / "span.bin"
    includes = []
    if filename == "angle_table.asm":
        # Generate from the quantization rule; never read a reference image.
        (scratch / "angle_table.generated.inc").write_text(nasm_source(), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "fixed_sine_table.asm":
        (scratch / "fixed_sine.generated.inc").write_text(sine_nasm_source(), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename in ("text2_pool.asm", "text2_pointers.asm"):
        part = "pool" if filename == "text2_pool.asm" else "pointers"
        (scratch / ("text2_" + part + ".generated.inc")).write_text(text2_nasm_source(bindings["TEXT_VARIANT"], part), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    defines = [f"-D{name}={value}" for name, value in bindings.items()]
    if filename == "plain_text.asm":
        (scratch / "plain_text.generated.inc").write_text(
            plain_text_nasm_source(bindings["TEXT_VARIANT"], bindings["TEXT_BLOCK"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "mact_random_data.asm":
        (scratch / "mact_random_data.generated.inc").write_text(audio_random_nasm_source(), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "keyboard_data.asm":
        (scratch / "keyboard_data.generated.inc").write_text(keyboard_nasm_source(bindings["KEYBOARD_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "keyboard_names.asm":
        (scratch / "keyboard_names.generated.inc").write_text(
            keyboard_names_nasm_source(bindings["TEXT_VARIANT"], bindings["KEY_NAME_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "keyboard_header_retention.asm":
        (scratch / "keyboard_header_retention.generated.inc").write_text(
            keyboard_header_nasm_source(bindings["TEXT_VARIANT"], bindings["HEADER_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "keyboard_record_retention.asm":
        (scratch / "keyboard_record_retention.generated.inc").write_text(
            keyboard_retention_nasm_source(bindings["TEXT_VARIANT"], bindings["RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "file_record_retention.asm":
        (scratch / "file_record_retention.generated.inc").write_text(
            file_retention_nasm_source(bindings["TEXT_VARIANT"], bindings["FILE_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "xmidi_tag_retention.asm":
        (scratch / "xmidi_tag_retention.generated.inc").write_text(
            xmidi_tag_nasm_source(bindings["TEXT_VARIANT"], bindings["TAG_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "xmidi_record_retention.asm":
        (scratch / "xmidi_record_retention.generated.inc").write_text(
            xmidi_retention_nasm_source(bindings["TEXT_VARIANT"], bindings["XMIDI_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "wad_record_retention.asm":
        (scratch / "wad_record_retention.generated.inc").write_text(
            wad_retention_nasm_source(bindings["TEXT_VARIANT"], bindings["WAD_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "script_record_retention.asm":
        (scratch / "script_record_retention.generated.inc").write_text(
            script_retention_nasm_source(bindings["TEXT_VARIANT"], bindings["SCRIPT_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "sdk_record_retention.asm":
        (scratch / "sdk_record_retention.generated.inc").write_text(
            sdk_retention_nasm_source(bindings["TEXT_VARIANT"], bindings["SDK_RETENTION_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    if filename == "player_gun_data.asm":
        (scratch / "player_gun_data.generated.inc").write_text(
            player_gun_nasm_source(bindings["DATA_UNIT"], bindings["DATA_PART"]), encoding="ascii")
        includes = ["-I", str(scratch.resolve()) + os.sep]
    subprocess.run([nasm, "-f", "bin", *includes, *defines, "-o", str(dest), filename],
                   cwd=ROOT / "src", check=True)
    return dest.read_bytes()


def replace_span(payload, name, offset, size, generated):
    if len(generated) != size:
        raise ValueError(f"{name}: expected {size} bytes, generated {len(generated)}")
    old = payload[offset:offset + size]
    if old != generated:
        difference = next(i for i, pair in enumerate(zip(old, generated)) if pair[0] != pair[1])
        raise ValueError(f"{name}: first mismatch at span offset {difference:#x}")
    payload[offset:offset + size] = generated


def restore_dos_stub(stub, nasm, scratch):
    spans = stub_source_spans()
    verify_stub_relocations(stub, spans)
    restored = bytearray(stub)
    header = restored_mz_header(spans)
    replace_span(restored, "source-defined MZ header", 0, LOAD_BASE, header)
    padding = restored_le_padding()
    replace_span(restored, "source-defined DOS-to-LE alignment", LOAD_BASE + LOAD_SIZE, len(padding), padding)
    for span in spans:
        code = assemble(nasm, scratch, span["source"], **span["bindings"])
        verify_stub_code(code, span)
        replace_span(restored, span["source"], LOAD_BASE + span["load_offset"], span["size"], code)
    return bytes(restored)


def verify(blob, size, crc, sha, name):
    if (len(blob), zlib.crc32(blob), hashlib.sha256(blob).hexdigest()) != (size, crc, sha):
        raise ValueError(f"{name} failed length, CRC32 or SHA-256 verification")


def rebuild(reference, stub, nasm, scratch, seed, shared_return, release, library):
    image = restored_image(reference, stub, release)
    debug = restored_debug(release)
    if encode_debug(debug) != image.debug:
        raise ValueError("Generated Watcom debug trailer differs from reference")
    payload = bytearray(image.payload)
    registrations = json.loads((INPUTS / "source-spans.json").read_text(encoding="utf-8"))
    covered = covered_source_spans(registrations[release])
    random_at = debug.symbol("random.c", "InitRandom_", 1)
    angle_at = debug.symbol("trigdat.c", "GetMyAngle_", 1)
    angle_table = debug.symbol("trigdat.c", "_AngTable", 3)
    sqrt_table = debug.symbol("engine.c", "_sqrtable", 3)
    random_code = b"" if "random.asm" in covered else assemble(nasm, scratch, "random.asm", SEED_A=seed, SEED_B=seed + 4, SEED_C=seed + 8)
    angle_code = b"" if "angle.asm" in covered else assemble(nasm, scratch, "angle.asm", ANG_TABLE=angle_table)
    table = assemble(nasm, scratch, "angle_table.asm")
    math_at = debug.symbol("engine.c", "ksqrt_", 1)
    engine_math = b"" if "engine_math.asm" in covered else assemble(
        nasm, scratch, "engine_math.asm", CODE_ORG=math_at, SHARED_RETURN=shared_return,
        SQRT_TABLE=sqrt_table,
        SQRT_BIAS=sqrt_table - 2,
        RECIP_TABLE=debug.symbol("engine.c", "_reciptable", 3),
        FPU_TEMP=debug.symbol("engine.c", "_fpuasm", 3),
    )
    if "engine_math.asm" not in covered:
        replace_span(payload, "Build Engine math", math_at, 270, engine_math)
    if "random.asm" not in covered:
        replace_span(payload, "DOS game PRNG", random_at, 370, random_code)
    if "angle.asm" not in covered:
        replace_span(payload, "GetMyAngle", angle_at, 383, angle_code)
    replace_span(payload, "AngTable", image.object_offset(3) + angle_table, 4096, table)

    # Additional complete symbolic modules have release-specific registrations.
    if image.objects[0][0] != registrations[release]["code_object_size"]:
        raise ValueError("Code object size differs from the coverage denominator")
    extra_source_bytes = 0
    for span in registrations[release].get("extra_sources", []):
        generated = assemble(nasm, scratch, span["source"], **span["bindings"])
        if hashlib.sha256(generated).hexdigest() != span["sha256"]:
            raise ValueError(f"{release}/{span['source']} failed pinned source verification")
        verify_module_relocations(generated, span, image)
        verify_covered_subspans(registrations[release], span, generated)
        replace_span(payload, span["source"], span["offset"], span["size"], generated)
        extra_source_bytes += len(generated)

    for span in object_source_spans(registrations[release]):
        generated = assemble(nasm, scratch, span["source"], **span["bindings"])
        if (len(generated), hashlib.sha256(generated).hexdigest()) != (span["size"], span["sha256"]):
            raise ValueError(f"{release}/{span['source']} failed pinned source verification")
        physical = physical_object_span(span, registrations[release], image)
        verify_module_relocations(generated, physical, image)
        replace_span(payload, span["source"], physical["offset"], span["size"], generated)
        extra_source_bytes += len(generated)

    padding = 0
    for index, obj in enumerate(image.objects[:-1]):
        start = image.object_offset(index + 1) + obj[0]
        end = image.object_offset(index + 2)
        pad = bytes(end - start)
        replace_span(payload, f"object {index + 1} page padding", start, len(pad), pad)
        padding += len(pad)

    runtime_bytes = 0
    if library is not None:
        manifest = INPUTS / "clib-code.json"
        for name, offset, code in link_clib(image, debug, library, manifest, release):
            replace_span(payload, f"Watcom {name}", offset, len(code), code)
            runtime_bytes += len(code)

    loader = restored_layout(release).loader(stub, payload)
    trailer = encode_debug(debug)
    result = loader + payload + trailer
    stats = dict(source=len(random_code) + len(angle_code) + len(table) + len(engine_math) + extra_source_bytes, padding=padding,
                 runtime=runtime_bytes, fixups=sum(map(len, image.fixup_pages)), loader=len(loader) - len(stub),
                 debug=len(trailer), debug_demand=len(debug.demand_data),
                 modules=len(debug.modules), symbols=len(debug.globals))
    return result, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("references", type=Path, help="archive binaries/powerslave-exhumed directory")
    parser.add_argument("--nasm", help="NASM executable or absolute path")
    parser.add_argument("--out", type=Path, default=ROOT / "out")
    parser.add_argument("--clib", type=Path, help="Watcom C/C++ 10.0a DOS LIB386/DOS/CLIB3R.LIB")
    args = parser.parse_args()
    library = read_clib(args.clib) if args.clib else None
    nasm = select_nasm(args.nasm)

    stub = (INPUTS / "dos-stub.bin").read_bytes()
    if hashlib.sha256(stub).hexdigest() != STUB_SHA256:
        raise ValueError("Fate DOS stub failed SHA-256 verification")

    originals = []
    for release, name, size, crc, sha, _, _ in TARGETS:
        path = args.references / release / name
        original = path.read_bytes()
        verify(original, size, crc, sha, str(path))
        originals.append(path.resolve())

    built = []
    with tempfile.TemporaryDirectory(prefix="ps-re-", dir=Path.cwd()) as temporary:
        stub = restore_dos_stub(stub, nasm, Path(temporary))
        if hashlib.sha256(stub).hexdigest() != STUB_SHA256:
            raise ValueError("Source-restored DOS stub failed SHA-256 verification")
        for original_path, (release, name, size, crc, sha, seed, shared_return) in zip(originals, TARGETS):
            target = args.out / release / name
            if target.resolve() in originals:
                raise ValueError(f"Output overlaps a historical reference: {target}")
            original = original_path.read_bytes()
            result, stats = rebuild(original, stub, nasm, Path(temporary), seed, shared_return, release, library)
            stats["stub_source"] = stub_source_bytes(stub_source_spans())
            verify(result, size, crc, sha, f"{release}/{name}")
            if result != original:
                raise ValueError(f"{release}/{name}: direct comparison failed")
            built.append((target, result, crc, stats))
    for target, result, crc, stats in built:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(result)
        print(f"{target}  {len(result):,} bytes  CRC32 {crc:08X}")
        print("  " + ", ".join(f"{key}={value:,}" for key, value in stats.items()))


if __name__ == "__main__":
    main()
